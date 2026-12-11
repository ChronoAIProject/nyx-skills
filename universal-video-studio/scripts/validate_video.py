#!/usr/bin/env python3
"""Validate a contiguous primary video timeline and optional MP4 stream metadata.
Exit 0 = checked items passed, 1 = validation failure, 2 = input/tool error.
No uploads, file modifications (except optional JSON report), or external Python dependencies.
"""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys


def _probe_decode(ffmpeg, video_path):
    p = subprocess.run(
        [ffmpeg, "-v", "error", "-xerror", "-i", str(video_path), "-map", "0:v:0", "-map", "0:a?", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    return p.returncode == 0 and not p.stderr.strip(), p.stderr.strip()


def _probe_audio_levels(ffmpeg, video_path):
    # Measure integrated LUFS + true peak (ebur128) and peak/mean volume (volumedetect).
    p = subprocess.run(
        [
            ffmpeg, "-hide_banner", "-nostats", "-i", str(video_path),
            "-map", "0:a:0", "-af", "volumedetect,ebur128=peak=true", "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
    )
    info = {"max_volume_db": None, "mean_volume_db": None, "integrated_lufs": None, "true_peak_dbtp": None}
    if p.returncode != 0:
        return info
    txt = p.stderr
    m_max = re.search(r"max_volume:\s*([-\d.]+)\s*dB", txt)
    m_mean = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", txt)
    # Summary block near the end of ebur128 output
    summary_idx = txt.rfind("Summary:")
    tail = txt[summary_idx:] if summary_idx != -1 else txt
    m_i = re.search(r"^\s*I:\s*([-\d.]+)\s*LUFS", tail, re.MULTILINE)
    m_tp = re.search(r"^\s*Peak:\s*([-\d.]+)\s*dBFS", tail, re.MULTILINE)
    if m_max:
        info["max_volume_db"] = float(m_max.group(1))
    if m_mean:
        info["mean_volume_db"] = float(m_mean.group(1))
    if m_i:
        info["integrated_lufs"] = float(m_i.group(1))
    if m_tp:
        info["true_peak_dbtp"] = float(m_tp.group(1))
    return info


def _probe_freezes(ffmpeg, video_path, min_duration=3.2):
    """Detect static frozen segments exceeding min_duration seconds (heuristic anti-PPT check)."""
    p = subprocess.run(
        [
            ffmpeg, "-hide_banner", "-nostats", "-i", str(video_path),
            "-vf", f"freezedetect=n=-50dB:d={min_duration}", "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
    )
    freezes = []
    cur_start = None
    for line in p.stderr.splitlines():
        m_s = re.search(r"freeze_start:\s*([\d.]+)", line)
        m_d = re.search(r"freeze_duration:\s*([\d.]+)", line)
        if m_s:
            cur_start = float(m_s.group(1))
        if m_d:
            freezes.append({"start_s": cur_start, "duration_s": float(m_d.group(1))})
            cur_start = None
    return freezes


def validate(t, video=None, check_decode=False, check_audio=False, check_web_compat=False, check_craft=False):
    checks = []
    media_info = None
    not_verified = [
        "per-frame timestamp cadence",
        "full audio/video playback",
        "semantic A/V synchronization",
        "subtitle readability",
        "visual/audio quality",
        "source rights",
        "story effectiveness",
    ]

    def check(name, ok, actual=None, expected=None):
        checks.append(dict(name=name, passed=bool(ok), actual=actual, expected=expected))

    def posint(x):
        return type(x) is int and x > 0

    if not isinstance(t, dict):
        raise ValueError("timeline must be a JSON object")
    fps = Fraction(str(t["fps"]))
    width, height, total = (t[k] for k in ("width", "height", "total_frames"))
    audio = t["audio_required"]
    if fps <= 0 or not all(posint(x) for x in (width, height, total)) or type(audio) is not bool:
        raise ValueError("invalid fps, dimensions, total_frames or audio_required")
    segs = t["segments"]
    if not isinstance(segs, list) or not segs:
        raise ValueError("segments must be a non-empty array")
    end, ids = 0, set()
    for i, s in enumerate(segs):
        a, b = s["start_frame"], s["end_frame"]
        ident = s["id"]
        if not isinstance(ident, str) or not ident:
            raise ValueError("each segment must have a non-empty string id")
        check(f"segment[{i}].unique_id", ident not in ids, ident, "unique")
        ids.add(ident)
        if type(a) is not int or type(b) is not int:
            raise ValueError("segment frame boundaries must be integers")
        check(f"segment[{i}].start", a == end, a, end)
        check(f"segment[{i}].bounds", 0 <= a < b <= total, [a, b], f"0 <= start < end <= {total}")
        end = b
    check("timeline_end", end == total, end, total)

    scope = "timeline only"
    if video is not None:
        if not video.is_file():
            raise ValueError(f"video does not exist: {video}")
        ffprobe = shutil.which("ffprobe")
        if ffprobe is None:
            raise ValueError("ffprobe not found")
        resolved = video.resolve()
        p = subprocess.run(
            [ffprobe, "-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", str(resolved)],
            capture_output=True,
            text=True,
        )
        if p.returncode:
            raise ValueError("ffprobe failed: " + p.stderr.strip())
        data = json.loads(p.stdout)
        streams = data.get("streams", [])
        fmt = data.get("format", {})
        vs = [s for s in streams if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")]
        aus = [s for s in streams if s.get("codec_type") == "audio"]
        check("primary_video_exists", len(vs) >= 1, len(vs), ">= 1")
        check("required_audio_exists", bool(aus) or not audio, len(aus), ">= 1" if audio else "optional")
        expected_duration = float(Fraction(total, 1) / fps)

        def numeric(x):
            try:
                return float(x)
            except (TypeError, ValueError):
                return None

        media_info = {
            "file_size_bytes": resolved.stat().st_size,
            "format_name": fmt.get("format_name"),
            "bit_rate": numeric(fmt.get("bit_rate")),
        }

        if vs:
            v = vs[0]
            media_info["video"] = {
                "codec_name": v.get("codec_name"),
                "profile": v.get("profile"),
                "pix_fmt": v.get("pix_fmt"),
                "width": v.get("width"),
                "height": v.get("height"),
                "avg_frame_rate": v.get("avg_frame_rate"),
                "nb_read_frames": v.get("nb_read_frames"),
                "duration": numeric(v.get("duration")),
            }
            check("dimensions", [v.get("width"), v.get("height")] == [width, height], [v.get("width"), v.get("height")], [width, height])
            rate = v.get("avg_frame_rate")
            try:
                rate_ok = Fraction(rate) == fps
            except (ValueError, ZeroDivisionError, TypeError):
                rate_ok = False
            check("average_fps", rate_ok, rate, str(fps))
            count = v.get("nb_read_frames")
            check("decoded_frame_count", str(count) == str(total), count, total)
            vd = numeric(v.get("duration"))
            check("video_duration", vd is not None and abs(vd - expected_duration) <= 1 / float(fps) + 0.001, vd, expected_duration)
            if check_web_compat:
                check("web_compat_video_codec", v.get("codec_name") == "h264", v.get("codec_name"), "h264")
                check("web_compat_pix_fmt", v.get("pix_fmt") == "yuv420p", v.get("pix_fmt"), "yuv420p")
            if aus:
                a0 = aus[0]
                media_info["audio"] = {
                    "codec_name": a0.get("codec_name"),
                    "sample_rate": a0.get("sample_rate"),
                    "channels": a0.get("channels"),
                    "duration": numeric(a0.get("duration")),
                }
                ad = numeric(a0.get("duration"))
                tolerance = max(0.1, 2 / float(fps))
                check("audio_duration", ad is not None and abs(ad - expected_duration) <= tolerance, ad, expected_duration)
                av = numeric(a0.get("start_time"))
                vv = numeric(v.get("start_time"))
                check("audio_video_start", av is not None and vv is not None and abs(av - vv) <= tolerance, None if av is None or vv is None else av - vv, f"within {tolerance:.3f}s")
                if check_web_compat:
                    check("web_compat_audio_codec", a0.get("codec_name") == "aac", a0.get("codec_name"), "aac")

        scope_parts = ["timeline", "selected stream metadata and decoded frame count"]
        ffmpeg = shutil.which("ffmpeg")
        if check_decode:
            if ffmpeg is None:
                raise ValueError("ffmpeg not found for --check-decode")
            ok_dec, dec_err = _probe_decode(ffmpeg, resolved)
            check("decode_integrity", ok_dec, "ok" if ok_dec else dec_err[:300], "zero decode errors")
            scope_parts.append("full ffmpeg decode pass")
        if check_audio and aus:
            if ffmpeg is None:
                raise ValueError("ffmpeg not found for --check-audio")
            levels = _probe_audio_levels(ffmpeg, resolved)
            media_info["audio_levels"] = levels
            mv = levels.get("max_volume_db")
            tp = levels.get("true_peak_dbtp")
            check("audio_not_silent", mv is not None and mv > -60.0, mv, "> -60.0 dB")
            if tp is not None:
                check("audio_true_peak_no_clip", tp <= -0.1, tp, "<= -0.1 dBFS")
            scope_parts.append("audio loudness/peak scan")
        if check_craft:
            if ffmpeg is None:
                raise ValueError("ffmpeg not found for --check-craft")
            seg_durs = [round(float(Fraction(s["end_frame"] - s["start_frame"], 1) / fps), 3) for s in segs]
            freezes = _probe_freezes(ffmpeg, resolved, min_duration=3.2)
            media_info["craft_diagnostics"] = {
                "segment_count": len(seg_durs),
                "min_segment_s": min(seg_durs),
                "max_segment_s": max(seg_durs),
                "long_static_freezes_gt_3_2s": freezes,
            }
            check("craft_no_long_static_freeze", len(freezes) == 0, len(freezes), "0 segments frozen > 3.2s")
            scope_parts.append("craft static-freeze & pacing diagnostics")
        scope = " + ".join(scope_parts)

    result = {
        "status": "PASS" if all(c["passed"] for c in checks) else "FAIL",
        "scope": scope,
        "not_verified": not_verified,
        "checks": checks,
    }
    if media_info is not None:
        result["media_info"] = media_info
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("timeline", type=Path)
    ap.add_argument("--video", type=Path)
    ap.add_argument("--report", type=Path)
    ap.add_argument("--check-decode", action="store_true", help="Run full ffmpeg decode error check.")
    ap.add_argument("--check-audio", action="store_true", help="Measure audio loudness (ebur128) and peak level.")
    ap.add_argument("--check-web-compat", action="store_true", help="Verify H.264 / yuv420p / AAC social delivery compatibility.")
    ap.add_argument("--check-craft", action="store_true", help="Run heuristic motion-craft check (flags static freezes > 3.2s and records segment pacing).")
    args = ap.parse_args()
    try:
        if args.report and args.report.resolve() in {p.resolve() for p in (args.timeline, args.video) if p}:
            raise ValueError("report must not overwrite the timeline or video")
        report = validate(
            json.loads(args.timeline.read_text(encoding="utf-8")),
            args.video,
            check_decode=args.check_decode,
            check_audio=args.check_audio,
            check_web_compat=args.check_web_compat,
            check_craft=args.check_craft,
        )
        output = json.dumps(report, ensure_ascii=False, indent=2)
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_text(output + "\n", encoding="utf-8")
        print(output)
        return 0 if report["status"] == "PASS" else 1
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError, AttributeError) as e:
        print(json.dumps({"status": "ERROR", "error": str(e)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
