#!/usr/bin/env python3
"""Read-only local environment probe for universal-video-studio.

Checks available video/audio/browser/font/TTS capabilities without installing
packages or modifying workspace files. Advisory only: never restricts creative
or technical route selection.
"""
import argparse
import importlib.util
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def run_cmd(cmd, timeout=10):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout, p.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        return -1, "", str(e)


def find_browser():
    candidates = [
        os.environ.get("UVS_CHROME_PATH"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        shutil.which("google-chrome"),
        shutil.which("google-chrome-stable"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    for c in candidates:
        if c and Path(c).is_file():
            return str(c)
    return None


def probe_ffmpeg():
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    info = {
        "ffmpeg": ffmpeg,
        "ffprobe": ffprobe,
        "version": None,
        "encoders": {},
        "filters": {},
    }
    if not ffmpeg:
        return info
    rc, out, _ = run_cmd([ffmpeg, "-version"])
    if rc == 0 and out:
        info["version"] = out.splitlines()[0].strip()
    rc, out, _ = run_cmd([ffmpeg, "-hide_banner", "-encoders"])
    if rc == 0:
        wanted = [
            "libx264", "h264_videotoolbox", "libx265", "libvpx-vp9",
            "prores_videotoolbox", "libsvtav1", "aac", "aac_at", "libopus", "libmp3lame",
        ]
        for enc in wanted:
            info["encoders"][enc] = f" {enc} " in out or f" {enc}\n" in out
    rc, out, _ = run_cmd([ffmpeg, "-hide_banner", "-filters"])
    if rc == 0:
        wanted_filters = [
            "drawtext", "subtitles", "ass", "loudnorm", "ebur128",
            "volumedetect", "xfade", "overlay", "scale", "scale_vt", "tile",
        ]
        for flt in wanted_filters:
            info["filters"][flt] = any(
                line.split()[1] == flt
                for line in out.splitlines()
                if len(line.split()) >= 2 and not line.startswith("Filters:")
            )
    return info


def probe_python():
    mods = [
        "PIL", "numpy", "scipy", "cv2", "matplotlib", "playwright",
        "moviepy", "imageio", "cairo", "edge_tts", "pydub", "manim",
    ]
    return {
        "executable": sys.executable,
        "version": platform.python_version(),
        "uv": shutil.which("uv"),
        "modules": {m: importlib.util.find_spec(m) is not None for m in mods},
    }


def probe_node():
    node = shutil.which("node")
    ver = None
    if node:
        rc, out, _ = run_cmd([node, "-v"])
        if rc == 0:
            ver = out.strip()
    return {
        "node": node,
        "version": ver,
        "npm": shutil.which("npm"),
        "npx": shutil.which("npx"),
    }


def probe_fonts():
    fc_list = shutil.which("fc-list")
    cjk_samples = []
    if fc_list:
        rc, out, _ = run_cmd([fc_list, ":lang=zh", "family"])
        if rc == 0:
            seen = []
            for line in out.splitlines():
                fam = line.split(",")[0].strip()
                if fam and fam not in seen:
                    seen.append(fam)
            cjk_samples = seen[:12]
    mac_coretext_cjk = platform.system() == "Darwin"
    return {
        "fc_list": fc_list,
        "cjk_families_sample": cjk_samples,
        "macos_coretext_pingfang_available": mac_coretext_cjk,
    }


def probe_tts(run_active_probe=False):
    say = shutil.which("say")
    edge_tts = shutil.which("edge-tts")
    info = {
        "say": say,
        "edge_tts": edge_tts,
        "say_voices_zh_en": [],
        "say_probe": "not_run",
    }
    if say:
        rc, out, _ = run_cmd([say, "-v", "?"])
        if rc == 0:
            zh_voices, en_voices = [], []
            for line in out.splitlines():
                m = re.match(r"^(.+?)\s+(zh_CN|zh_TW|zh_HK|en_US)\s+#", line)
                if m:
                    entry = f"{m.group(1).strip()} ({m.group(2)})"
                    if m.group(2).startswith("zh_"):
                        zh_voices.append(entry)
                    else:
                        en_voices.append(entry)
            info["say_voices_zh_en"] = zh_voices + en_voices[:10]
        if run_active_probe:
            ffprobe = shutil.which("ffprobe")
            with tempfile.TemporaryDirectory(prefix="uvs_tts_probe_") as td:
                aiff = Path(td) / "probe.aiff"
                rc, _, err = run_cmd([say, "-o", str(aiff), "test"], timeout=10)
                if rc != 0 or not aiff.is_file():
                    info["say_probe"] = f"failed: {err.strip()}"
                elif ffprobe:
                    rc2, out2, _ = run_cmd(
                        [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(aiff)]
                    )
                    dur = out2.strip()
                    try:
                        val = float(dur)
                        info["say_probe"] = f"ok ({val:.2f}s)" if val > 0 else "silent_or_blocked (0s)"
                    except ValueError:
                        info["say_probe"] = f"silent_or_blocked (duration={dur or 'N/A'}, size={aiff.stat().st_size}B)"
                else:
                    info["say_probe"] = f"written ({aiff.stat().st_size}B, ffprobe unavailable)"
    return info


def build_advisories(report):
    notes = []
    ff = report["ffmpeg"]
    if not ff["ffmpeg"] or not ff["ffprobe"]:
        notes.append("ffmpeg/ffprobe missing: cannot encode MP4 or run stream metadata checks.")
    else:
        if not ff["filters"].get("drawtext") and not ff["filters"].get("subtitles"):
            notes.append(
                "FFmpeg lacks drawtext/subtitles/ass filters (built without libfreetype/libass). "
                "Render burned-in text/subtitles via HTML/CSS/SVG/Canvas, Pillow, or soft-mux SRT (mov_text)."
            )
        if ff["encoders"].get("h264_videotoolbox"):
            notes.append("Hardware H.264 encoder (h264_videotoolbox) available alongside software libx264.")
    if report["browser"]["executable"] and report["node"]["node"] and not report["python"]["modules"]["playwright"]:
        notes.append(
            "Playwright is not installed, but system Chrome/Chromium + Node.js are available. "
            "Built-in scripts/render_cdp.mjs can drive window.renderFrame(t) over --remote-debugging-pipe with zero npm dependencies."
        )
    if not report["python"]["modules"]["PIL"] and report["python"]["uv"]:
        notes.append(
            "System Python lacks Pillow/numpy; use stdlib Python + Chrome/SVG/FFmpeg, or run ephemeral packages via `uv run --with pillow` when network is available."
        )
    if isinstance(report["tts"]["say_probe"], str) and report["tts"]["say_probe"].startswith("silent_or_blocked"):
        notes.append(
            "macOS `say` produced an empty/silent AIFF (common inside restricted sandboxes blocking SpeechSynthesisServer). "
            "Always verify TTS output duration with ffprobe; run outside sandbox or use another voice source if voiceover is required."
        )
    return notes


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--probe-tts", action="store_true", help="Actively synthesize a short sample with `say` to check sandbox/TTS health.")
    ap.add_argument("--out", type=Path, help="Optional path to write JSON report.")
    args = ap.parse_args()

    browser_path = find_browser()
    report = {
        "os": platform.platform(),
        "machine": platform.machine(),
        "ffmpeg": probe_ffmpeg(),
        "python": probe_python(),
        "node": probe_node(),
        "browser": {
            "executable": browser_path,
            "cdp_pipe_ready": bool(browser_path and shutil.which("node")),
        },
        "fonts": probe_fonts(),
        "tts": probe_tts(run_active_probe=args.probe_tts),
        "other_bins": {
            b: shutil.which(b)
            for b in ("sips", "afconvert", "sox", "magick", "rsvg-convert", "cairosvg")
        },
    }
    report["advisories"] = build_advisories(report)

    out_str = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(out_str + "\n", encoding="utf-8")
    print(out_str)
    return 0


if __name__ == "__main__":
    sys.exit(main())
