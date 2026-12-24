#!/usr/bin/env python3
"""check_timeline.py: verify data/timeline.json against script.json, audio WAVs and SRT.

Checks:
- L01..L13 all present, ordered, script_version matches script.json
- duration_sec equals real 48 kHz WAV duration (<= 2 ms)
- start/end arithmetic: head 0.8, gap 0.25, tail 0.8
- frame rule: frame == floor(sec*30 + 0.5)
- frames non-overlapping and strictly increasing; last end_frame <= total_frames
- total_frames == floor(total_sec*30+0.5); video_sec == total_frames/30
- SRT: 13 cues, valid timecodes, non-overlapping, >= 1.0 s each, text matches subtitle_text
"""
from __future__ import annotations

import json
import math
import re
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "data" / "script.json"
TIMELINE = ROOT / "data" / "timeline.json"
LINES_DIR = ROOT / "dist" / "audio" / "lines"
SRT = ROOT / "dist" / "vanadium-frontier-animation.srt"
FPS = 30


def frame_of(sec: float) -> int:
    return int(math.floor(sec * FPS + 0.5))


def main() -> int:
    errors: list[str] = []
    script = json.loads(SCRIPT.read_text(encoding="utf-8"))
    tl = json.loads(TIMELINE.read_text(encoding="utf-8"))
    lines = script["lines"]
    entries = tl["lines"]

    if tl.get("fps") != FPS:
        errors.append(f"fps {tl.get('fps')} != 30")
    if tl.get("script_version") != script.get("script_version"):
        errors.append("timeline script_version != script.json script_version")
    if [e["line_id"] for e in entries] != [l["line_id"] for l in lines]:
        errors.append("timeline line ids do not match script.json order")

    prev_end = None
    prev_end_frame = None
    for i, (l, e) in enumerate(zip(lines, entries)):
        wav = LINES_DIR / e["audio_file"]
        if not wav.exists():
            errors.append(f"{e['line_id']}: missing {wav}")
            continue
        with wave.open(str(wav), "rb") as w:
            dur = w.getnframes() / w.getframerate()
        if abs(e["duration_sec"] - dur) > 0.002:
            errors.append(f"{e['line_id']}: duration {e['duration_sec']} != wav {dur:.4f}")
        want_start = 0.8 if i == 0 else round(prev_end + 0.25, 4)
        if abs(e["start_sec"] - want_start) > 0.002:
            errors.append(f"{e['line_id']}: start {e['start_sec']} != expected {want_start}")
        if abs((e["start_sec"] + e["duration_sec"]) - e["end_sec"]) > 0.002:
            errors.append(f"{e['line_id']}: end != start + duration")
        if e["start_frame"] != frame_of(e["start_sec"]):
            errors.append(f"{e['line_id']}: start_frame {e['start_frame']} != {frame_of(e['start_sec'])}")
        if e["end_frame"] != frame_of(e["end_sec"]):
            errors.append(f"{e['line_id']}: end_frame {e['end_frame']} != {frame_of(e['end_sec'])}")
        if e["end_frame"] <= e["start_frame"]:
            errors.append(f"{e['line_id']}: non-positive frame span")
        if prev_end_frame is not None and e["start_frame"] <= prev_end_frame:
            errors.append(f"{e['line_id']}: frame overlap with previous line")
        prev_end = e["end_sec"]
        prev_end_frame = e["end_frame"]

    total_sec = entries[-1]["end_sec"] + 0.8
    if abs(tl["total_sec"] - total_sec) > 0.002:
        errors.append(f"total_sec {tl['total_sec']} != {total_sec:.4f}")
    if tl["total_frames"] != frame_of(tl["total_sec"]):
        errors.append(f"total_frames {tl['total_frames']} != {frame_of(tl['total_sec'])}")
    if abs(tl["video_sec"] - tl["total_frames"] / FPS) > 1e-4:
        errors.append("video_sec != total_frames/FPS")

    # SRT
    srt_ok = SRT.exists()
    if not srt_ok:
        errors.append(f"missing SRT {SRT}")
    else:
        text = SRT.read_text(encoding="utf-8").strip()
        blocks = re.split(r"\n\s*\n", text)
        if len(blocks) != len(lines):
            errors.append(f"SRT cue count {len(blocks)} != {len(lines)}")
        ts_re = re.compile(r"^(\d\d):(\d\d):(\d\d),(\d\d\d) --> (\d\d):(\d\d):(\d\d),(\d\d\d)$")
        def secs(h, m, s, ms): return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0
        prev = None
        for i, blk in enumerate(blocks):
            parts = blk.splitlines()
            if len(parts) < 3:
                errors.append(f"SRT block {i+1} malformed")
                continue
            m = ts_re.match(parts[1].strip())
            if not m:
                errors.append(f"SRT block {i+1} bad timecode: {parts[1]!r}")
                continue
            a = secs(*m.groups()[:4]); b = secs(*m.groups()[4:])
            if b <= a:
                errors.append(f"SRT block {i+1} negative/zero span")
            if b - a < 1.0:
                errors.append(f"SRT block {i+1} shorter than 1.0 s")
            if prev is not None and a < prev - 1e-6:
                errors.append(f"SRT block {i+1} overlaps previous")
            prev = b
            e = entries[i]
            if abs(a - e["start_sec"]) > 0.002 or abs(b - e["end_sec"]) > 0.002:
                errors.append(f"SRT block {i+1} timecode does not match timeline")
            sub = " ".join(parts[2:]).strip()
            want = lines[i]["subtitle_text"]
            if sub != want:
                errors.append(f"SRT block {i+1} text mismatch: {sub!r} != {want!r}")
            for row in sub.splitlines():
                if len(re.findall(r"[\u4e00-\u9fff]", row)) > 28:
                    errors.append(f"SRT block {i+1} line longer than 28 CJK chars")
            if len(parts) - 2 > 2:
                errors.append(f"SRT block {i+1} more than 2 lines")

    print("PASS" if not errors else "FAIL")
    print(f"script_version={tl.get('script_version')} lines={len(entries)} total_sec={tl['total_sec']} total_frames={tl['total_frames']} fps={tl['fps']}")
    print(f"srt={'present' if srt_ok else 'missing'} srt_cues={len(blocks) if srt_ok else 0}")
    for e in errors:
        print("ERROR", e)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
