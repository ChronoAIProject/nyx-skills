#!/usr/bin/env node
/**
 * Zero-dependency deterministic browser frame renderer for universal-video-studio.
 *
 * Drives system Chrome/Chromium via Chrome DevTools Protocol over --remote-debugging-pipe
 * (no TCP ports, no Playwright/Puppeteer, works offline and inside sandboxes).
 *
 * Scene HTML contract:
 *   - Defines `window.renderFrame(t, frameIndex, fps)` (sync or async; 1-arg `renderFrame(t)` works).
 *   - Optional `window.__SCENE_READY__` Promise awaited before capturing frames.
 *
 * Optional helper: never mandatory. Choose any other renderer (Remotion, Motion Canvas,
 * Playwright, Python/Pillow, FFmpeg, etc.) whenever better suited to the project.
 */

import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

function parseArgs(argv) {
  const opts = {
    html: null,
    timeline: null,
    width: null,
    height: null,
    fps: null,
    totalFrames: null,
    startFrame: 0,
    endFrame: null,
    frames: null,
    outDir: null,
    contactSheet: null,
    contactCols: 3,
    video: null,
    audio: null,
    codec: "libx264",
    crf: "18",
    preset: "medium",
    pixFmt: "yuv420p",
    format: "png",
    jpegQuality: 92,
    dpr: 1,
    chrome: null,
    settleRafs: 2,
    gpu: false,
    quiet: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    const next = () => {
      if (i + 1 >= argv.length) throw new Error(`Missing value for ${k}`);
      return argv[++i];
    };
    switch (k) {
      case "--html": opts.html = next(); break;
      case "--timeline": opts.timeline = next(); break;
      case "--width": opts.width = Number(next()); break;
      case "--height": opts.height = Number(next()); break;
      case "--fps": opts.fps = next(); break;
      case "--total-frames": opts.totalFrames = Number(next()); break;
      case "--start-frame": opts.startFrame = Number(next()); break;
      case "--end-frame": opts.endFrame = Number(next()); break;
      case "--frames": opts.frames = next().split(",").map(s => Number(s.trim())).filter(Number.isFinite); break;
      case "--out-dir": opts.outDir = next(); break;
      case "--contact-sheet": opts.contactSheet = next(); break;
      case "--contact-cols": opts.contactCols = Number(next()); break;
      case "--video": opts.video = next(); break;
      case "--audio": opts.audio = next(); break;
      case "--codec": opts.codec = next(); break;
      case "--crf": opts.crf = next(); break;
      case "--preset": opts.preset = next(); break;
      case "--pix-fmt": opts.pixFmt = next(); break;
      case "--format": opts.format = next(); break;
      case "--jpeg-quality": opts.jpegQuality = Number(next()); break;
      case "--dpr": opts.dpr = Number(next()); break;
      case "--chrome": opts.chrome = next(); break;
      case "--settle-rafs": opts.settleRafs = Number(next()); break;
      case "--gpu": opts.gpu = true; break;
      case "--quiet": opts.quiet = true; break;
      case "-h":
      case "--help":
        console.log(`Usage: node render_cdp.mjs --html scene.html [options]

Options:
  --timeline <file>       Read width, height, fps, total_frames from timeline.json
  --width <px>            Viewport width (overrides timeline)
  --height <px>           Viewport height (overrides timeline)
  --fps <num|a/b>         Rational or numeric FPS (e.g. 30/1, 30000/1001)
  --total-frames <n>      Total frame count
  --start-frame <n>       Start frame inclusive (default 0)
  --end-frame <n>         End frame exclusive (default total_frames)
  --frames <f1,f2,...>    Render specific frames (for preview / contact sheet)
  --out-dir <dir>         Write captured frame images to directory
  --contact-sheet <png>   Build a tiled contact sheet PNG from --frames via ffmpeg
  --contact-cols <n>      Columns in contact sheet (default 3)
  --video <mp4>           Pipe captured frames directly to ffmpeg to encode video
  --audio <path>          Optional audio track to mux when encoding --video
  --codec <name>          FFmpeg video encoder (default libx264; e.g. h264_videotoolbox)
  --crf <val>             CRF for libx264 (default 18)
  --preset <name>         x264 preset (default medium)
  --pix-fmt <fmt>         Output pixel format (default yuv420p)
  --format <png|jpeg>     CDP screenshot format (default png)
  --dpr <n>               Device scale factor (default 1)
  --chrome <path>         Explicit Chrome/Chromium binary path
  --gpu                   Allow GPU acceleration (default uses software rendering)
  --quiet                 Suppress progress output`);
        process.exit(0);
      default:
        throw new Error(`Unknown option: ${k}`);
    }
  }
  return opts;
}

function parseRational(fpsStr) {
  const s = String(fpsStr).trim();
  if (s.includes("/")) {
    const [a, b] = s.split("/").map(Number);
    if (!Number.isFinite(a) || !Number.isFinite(b) || a <= 0 || b <= 0) {
      throw new Error(`Invalid rational fps: ${fpsStr}`);
    }
    return { num: a, den: b, value: a / b, str: `${a}/${b}` };
  }
  const v = Number(s);
  if (!Number.isFinite(v) || v <= 0) throw new Error(`Invalid fps: ${fpsStr}`);
  return { num: v, den: 1, value: v, str: s };
}

function findChrome(explicitPath) {
  const candidates = [
    explicitPath,
    process.env.UVS_CHROME_PATH,
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
  ].filter(Boolean);
  for (const c of candidates) {
    if (fs.existsSync(c)) return c;
  }
  throw new Error("No Chrome/Chromium executable found. Pass --chrome or set UVS_CHROME_PATH.");
}

class CDPPipeClient {
  constructor(chromePath, userDataDir, useGpu) {
    const args = [
      "--headless=new",
      "--no-sandbox",
      "--disable-background-networking",
      "--disable-default-apps",
      "--disable-extensions",
      "--disable-sync",
      "--disable-translate",
      "--metrics-recording-only",
      "--mute-audio",
      "--no-first-run",
      "--hide-scrollbars",
      "--allow-file-access-from-files",
      `--user-data-dir=${userDataDir}`,
      "--remote-debugging-pipe",
      "about:blank",
    ];
    if (!useGpu) {
      args.splice(2, 0, "--disable-gpu", "--use-gl=angle", "--use-angle=swiftshader");
    }
    this.proc = spawn(chromePath, args, {
      stdio: ["ignore", "ignore", "pipe", "pipe", "pipe"],
    });
    this.stderrLines = [];
    this.proc.stderr.on("data", chunk => {
      if (this.stderrLines.length < 40) {
        this.stderrLines.push(chunk.toString("utf8"));
      }
    });
    this.nextId = 0;
    this.pending = new Map();
    this.eventWaiters = new Map();
    this.buf = Buffer.alloc(0);
    this.proc.stdio[4].on("data", chunk => {
      this.buf = Buffer.concat([this.buf, chunk]);
      let idx;
      while ((idx = this.buf.indexOf(0)) !== -1) {
        const raw = this.buf.subarray(0, idx).toString("utf8");
        this.buf = this.buf.subarray(idx + 1);
        if (!raw) continue;
        const msg = JSON.parse(raw);
        if (msg.id && this.pending.has(msg.id)) {
          const { resolve, reject } = this.pending.get(msg.id);
          this.pending.delete(msg.id);
          if (msg.error) reject(new Error(`CDP error ${msg.error.code}: ${msg.error.message}`));
          else resolve(msg.result);
        } else if (msg.method && this.eventWaiters.has(msg.method)) {
          const list = this.eventWaiters.get(msg.method);
          this.eventWaiters.delete(msg.method);
          for (const resolve of list) resolve(msg.params);
        }
      }
    });
    this.exited = new Promise(resolve => {
      this.proc.on("exit", (code, signal) => resolve({ code, signal }));
    });
  }

  send(method, params = {}, sessionId = undefined) {
    return new Promise((resolve, reject) => {
      const id = ++this.nextId;
      this.pending.set(id, { resolve, reject });
      const payload = sessionId ? { id, method, params, sessionId } : { id, method, params };
      this.proc.stdio[3].write(JSON.stringify(payload) + "\0");
    });
  }

  waitForEvent(method, timeoutMs = 15000) {
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error(`Timed out waiting for ${method}`)), timeoutMs);
      const wrapped = params => {
        clearTimeout(timer);
        resolve(params);
      };
      if (!this.eventWaiters.has(method)) this.eventWaiters.set(method, []);
      this.eventWaiters.get(method).push(wrapped);
    });
  }

  async close() {
    try {
      await Promise.race([
        this.send("Browser.close"),
        new Promise(r => setTimeout(r, 1000)),
      ]);
    } catch {
      // Ignore shutdown errors
    }
    this.proc.kill("SIGTERM");
    await Promise.race([this.exited, new Promise(r => setTimeout(r, 2000))]);
    if (this.proc.exitCode === null) {
      this.proc.kill("SIGKILL");
      await this.exited;
    }
  }
}

function runFfmpeg(args) {
  return new Promise((resolve, reject) => {
    const p = spawn("ffmpeg", args, { stdio: ["ignore", "pipe", "pipe"] });
    let err = "";
    p.stderr.on("data", d => { err += d.toString("utf8"); });
    p.on("exit", code => {
      if (code === 0) resolve();
      else reject(new Error(`ffmpeg exited with code ${code}:\n${err.slice(-1500)}`));
    });
  });
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (!opts.html) throw new Error("--html <scene.html> is required");

  if (opts.timeline) {
    const tl = JSON.parse(fs.readFileSync(opts.timeline, "utf8"));
    opts.width ??= tl.width;
    opts.height ??= tl.height;
    opts.fps ??= String(tl.fps);
    opts.totalFrames ??= tl.total_frames;
  }

  if (!opts.width || !opts.height) throw new Error("width and height are required (via --timeline or --width/--height)");
  if (!opts.fps) opts.fps = "30/1";
  const fps = parseRational(opts.fps);

  let frameList;
  if (opts.frames && opts.frames.length > 0) {
    frameList = opts.frames;
  } else {
    const end = opts.endFrame ?? opts.totalFrames;
    if (!Number.isInteger(end) || end <= opts.startFrame) {
      throw new Error("Specify --frames or valid --total-frames / --end-frame");
    }
    frameList = [];
    for (let f = opts.startFrame; f < end; f++) frameList.push(f);
  }

  if (!opts.outDir && !opts.video && !opts.contactSheet) {
    throw new Error("Specify at least one output: --video, --out-dir, or --contact-sheet");
  }

  const htmlAbs = path.resolve(opts.html);
  if (!fs.existsSync(htmlAbs)) throw new Error(`HTML file not found: ${htmlAbs}`);
  const pageUrl = pathToFileURL(htmlAbs).href;

  const chromePath = findChrome(opts.chrome);
  const tmpProfile = fs.mkdtempSync(path.join(os.tmpdir(), "uvs_chrome_"));
  let tmpContactDir = null;

  if (opts.outDir) fs.mkdirSync(opts.outDir, { recursive: true });
  if (opts.contactSheet) {
    fs.mkdirSync(path.dirname(path.resolve(opts.contactSheet)), { recursive: true });
    if (!opts.outDir) tmpContactDir = fs.mkdtempSync(path.join(os.tmpdir(), "uvs_contact_"));
  }
  if (opts.video) fs.mkdirSync(path.dirname(path.resolve(opts.video)), { recursive: true });

  const client = new CDPPipeClient(chromePath, tmpProfile, opts.gpu);
  let ffProc = null;
  let ffDone = null;

  try {
    const { targetInfos } = await client.send("Target.getTargets");
    const pageTarget = targetInfos.find(t => t.type === "page");
    if (!pageTarget) throw new Error("Failed to locate initial Chrome page target");
    const { sessionId } = await client.send("Target.attachToTarget", {
      targetId: pageTarget.targetId,
      flatten: true,
    });

    await client.send("Page.enable", {}, sessionId);
    await client.send("Runtime.enable", {}, sessionId);
    await client.send("Emulation.setDeviceMetricsOverride", {
      width: opts.width,
      height: opts.height,
      deviceScaleFactor: opts.dpr,
      mobile: false,
    }, sessionId);

    const loadPromise = client.waitForEvent("Page.loadEventFired", 30000);
    await client.send("Page.navigate", { url: pageUrl }, sessionId);
    await loadPromise;

    const initEval = await client.send("Runtime.evaluate", {
      expression: `(async () => {
        if (document.fonts && document.fonts.ready) await document.fonts.ready;
        if (window.__SCENE_READY__) await window.__SCENE_READY__;
        return typeof window.renderFrame === 'function';
      })()`,
      awaitPromise: true,
      returnByValue: true,
    }, sessionId);

    if (initEval.exceptionDetails) {
      throw new Error(`Scene init error: ${JSON.stringify(initEval.exceptionDetails)}`);
    }
    if (!initEval.result || initEval.result.value !== true) {
      throw new Error("Scene HTML must define `window.renderFrame(t, frameIndex, fps)`");
    }

    if (opts.video) {
      const ffArgs = [
        "-y",
        "-f", "image2pipe",
        "-vcodec", opts.format === "jpeg" ? "mjpeg" : "png",
        "-framerate", fps.str,
        "-i", "pipe:0",
      ];
      if (opts.audio) {
        ffArgs.push("-i", path.resolve(opts.audio));
      }
      ffArgs.push("-c:v", opts.codec);
      if (opts.codec === "libx264") {
        ffArgs.push("-preset", opts.preset, "-crf", String(opts.crf));
      } else if (opts.codec === "h264_videotoolbox") {
        ffArgs.push("-b:v", "6M");
      }
      if (opts.format === "jpeg" && opts.pixFmt === "yuv420p") {
        ffArgs.push(
          "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
          "-color_range", "tv",
          "-colorspace", "bt709",
          "-color_primaries", "bt709",
          "-color_trc", "bt709",
        );
      } else {
        ffArgs.push("-pix_fmt", opts.pixFmt);
      }
      ffArgs.push("-r", fps.str);
      if (opts.audio) {
        ffArgs.push("-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2");
      }
      ffArgs.push("-movflags", "+faststart", path.resolve(opts.video));

      ffProc = spawn("ffmpeg", ffArgs, { stdio: ["pipe", "pipe", "pipe"] });
      let ffErr = "";
      ffProc.stderr.on("data", d => { ffErr += d.toString("utf8"); });
      ffDone = new Promise((resolve, reject) => {
        ffProc.on("exit", code => {
          if (code === 0) resolve();
          else reject(new Error(`ffmpeg exited with code ${code}:\n${ffErr.slice(-2000)}`));
        });
      });
    }

    const startTime = Date.now();
    const ext = opts.format === "jpeg" ? "jpg" : "png";
    const imgDir = opts.outDir || tmpContactDir;
    const contactFiles = [];

    for (let i = 0; i < frameList.length; i++) {
      const f = frameList[i];
      const t = f / fps.value;
      const evalRes = await client.send("Runtime.evaluate", {
        expression: `(async () => {
          await window.renderFrame(${t}, ${f}, ${fps.value});
          for (let k = 0; k < ${opts.settleRafs}; k++) {
            await new Promise(r => requestAnimationFrame(r));
          }
        })()`,
        awaitPromise: true,
      }, sessionId);
      if (evalRes.exceptionDetails) {
        throw new Error(`renderFrame error at frame ${f}: ${JSON.stringify(evalRes.exceptionDetails)}`);
      }

      const shotParams = {
        format: opts.format,
        fromSurface: true,
        captureBeyondViewport: false,
      };
      if (opts.format === "jpeg") shotParams.quality = opts.jpegQuality;
      const { data } = await client.send("Page.captureScreenshot", shotParams, sessionId);
      const buf = Buffer.from(data, "base64");

      if (imgDir) {
        const fname = path.join(imgDir, `frame_${String(f).padStart(6, "0")}.${ext}`);
        fs.writeFileSync(fname, buf);
        contactFiles.push(fname);
      }
      if (ffProc) {
        if (!ffProc.stdin.write(buf)) {
          await new Promise(resolve => ffProc.stdin.once("drain", resolve));
        }
      }
      if (!opts.quiet && ((i + 1) % 30 === 0 || i + 1 === frameList.length)) {
        const elapsed = ((Date.now() - startTime) / 1000).toFixed(1);
        const rate = ((i + 1) / Math.max(0.01, (Date.now() - startTime) / 1000)).toFixed(1);
        process.stderr.write(`\rRendered ${i + 1}/${frameList.length} frames (${rate} fps, ${elapsed}s)`);
      }
    }
    if (!opts.quiet) process.stderr.write("\n");

    if (ffProc) {
      ffProc.stdin.end();
      await ffDone;
    }

    if (opts.contactSheet && contactFiles.length > 0) {
      const cols = Math.max(1, Math.min(opts.contactCols, contactFiles.length));
      const rows = Math.ceil(contactFiles.length / cols);
      const listFile = path.join(imgDir, "_contact_list.txt");
      const content = contactFiles.map(p => `file '${p.replace(/'/g, "'\\''")}'`).join("\n") + "\n";
      fs.writeFileSync(listFile, content, "utf8");
      const tileW = opts.width >= opts.height ? 480 : 320;
      await runFfmpeg([
        "-y", "-f", "concat", "-safe", "0", "-i", listFile,
        "-vf", `scale=${tileW}:-2,tile=${cols}x${rows}:padding=8:margin=8:color=0x111827`,
        "-frames:v", "1",
        path.resolve(opts.contactSheet),
      ]);
      fs.rmSync(listFile, { force: true });
    }

    console.log(JSON.stringify({
      status: "OK",
      frames_rendered: frameList.length,
      width: opts.width,
      height: opts.height,
      fps: fps.str,
      video: opts.video ? path.resolve(opts.video) : null,
      out_dir: opts.outDir ? path.resolve(opts.outDir) : null,
      contact_sheet: opts.contactSheet ? path.resolve(opts.contactSheet) : null,
      elapsed_seconds: Number(((Date.now() - startTime) / 1000).toFixed(2)),
    }, null, 2));
  } finally {
    await client.close();
    for (const d of [tmpProfile, tmpContactDir]) {
      if (!d) continue;
      try {
        fs.rmSync(d, { recursive: true, force: true, maxRetries: 6, retryDelay: 150 });
      } catch {
        // Best-effort temp cleanup if a Chrome helper flushes late
      }
    }
  }
}

main().catch(err => {
  console.error(err.stack || String(err));
  process.exit(1);
});
