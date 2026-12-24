#!/usr/bin/env python3
"""check_timeline.py (M9): verify data/timeline.json against script, pacing, WAVs and SRT.

Reads the pauses from data/pacing.json (no hardcoded gap).
Checks:
- script_version and pacing_version match their sources
- L01..L13 all present, ordered
- duration_sec equals real 48 kHz per-line WAV duration (<= 2 ms)
- start = previous end + previous gap (first: head_sec); end = start + duration
- gap_after_sec equals pacing gap (last line: 0.0, tail_sec applies)
- frame rule: frame == floor(sec*30 + 0.5); gap_end_frame likewise; no frame overlap
- total_sec, total_frames, video_sec, gaps_total_sec consistent
- master WAV: 48 kHz mono s16le, duration == video_sec (<= 1 frame)
- SRT: 13 cues matching line speech intervals (never spanning a gap), valid, >= 1 s, text == subtitle_text, <= 28 CJK chars/line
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
PACING = ROOT / "data" / "pacing.json"
TIMELINE = ROOT / "data" / "timeline.json"
LINES_DIR = ROOT / "dist" / "audio" / "lines"
MASTER = ROOT / "dist" / "audio" / "vanadium_voiceover_48k_mono.wav"
SRT = ROOT / "dist" / "vanadium-frontier-animation.srt"
FPS = 30


def frame_of(sec: float) -> int:
    return int(math.floor(sec * FPS + 0.5))


def main() -> int:
    errors: list[str] = []
    script = json.loads(SCRIPT.read_text(encoding="utf-8"))
    pacing = json.loads(PACING.read_text(encoding="utf-8"))
    tl = json.loads(TIMELINE.read_text(encoding="utf-8"))
    lines = script["lines"]
    entries = tl["lines"]
    gaps = {g["line_id"]: float(g["gap_after_sec"]) for g in pacing["gaps"]}
    head, tail = float(pacing["head_sec"]), float(pacing["tail_sec"])

    if tl.get("fps") != FPS:
        errors.append(f"fps {tl.get('fps')} != 30")
    if tl.get("script_version") != script.get("script_version"):
        errors.append("timeline script_version != script.json")
    if tl.get("pacing_version") != pacing.get("pacing_version"):
        errors.append("timeline pacing_version != pacing.json")
    if [e["line_id"] for e in entries] != [l["line_id"] for l in lines]:
        errors.append("timeline line ids do not match script.json order")

    prev_end_sec = None
    prev_end_frame = None
    for i, (l, e) in enumerate(zip(lines, entries)):
        lid = e["line_id"]
        wav = LINES_DIR / e["audio_file"]
        if not wav.exists():
            errors.append(f"{lid}: missing {wav}")
            continue
        with wave.open(str(wav), "rb") as w:
            if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, 48000):
                errors.append(f"{lid}: line wav format mismatch")
            dur = w.getnframes() / w.getframerate()
        if abs(e["duration_sec"] - dur) > 0.002:
            errors.append(f"{lid}: duration {e['duration_sec']} != wav {dur:.4f}")
        want_gap = gaps.get(lid, 0.0)
        if abs(e.get("gap_after_sec", -1) - want_gap) > 1e-6:
            errors.append(f"{lid}: gap_after_sec {e.get('gap_after_sec')} != pacing {want_gap}")
        want_start = head if i == 0 else round(prev_end_sec + gaps[lines[i - 1]["line_id"]], 4)
        if abs(e["start_sec"] - want_start) > 0.002:
            errors.append(f"{lid}: start {e['start_sec']} != expected {want_start}")
        if abs((e["start_sec"] + e["duration_sec"]) - e["end_sec"]) > 0.002:
            errors.append(f"{lid}: end != start + duration")
        if e["start_frame"] != frame_of(e["start_sec"]):
            errors.append(f"{lid}: start_frame {e['start_frame']} != {frame_of(e['start_sec'])}")
        if e["end_frame"] != frame_of(e["end_sec"]):
            errors.append(f"{lid}: end_frame {e['end_frame']} != {frame_of(e['end_sec'])}")
        if e.get("gap_end_frame") != frame_of(e["end_sec"] + want_gap):
            errors.append(f"{lid}: gap_end_frame {e.get('gap_end_frame')} != {frame_of(e['end_sec'] + want_gap)}")
        if e["end_frame"] <= e["start_frame"]:
            errors.append(f"{lid}: non-positive frame span")
        if prev_end_frame is not None and e["start_frame"] <= prev_end_frame:
            errors.append(f"{lid}: frame overlap with previous line")
        prev_end_sec = e["end_sec"]
        prev_end_frame = e["end_frame"]

    total_sec = round(entries[-1]["end_sec"] + tail, 4)
    if abs(tl["total_sec"] - total_sec) > 0.002:
        errors.append(f"total_sec {tl['total_sec']} != {total_sec}")
    if tl["total_frames"] != frame_of(tl["total_sec"]):
        errors.append(f"total_frames {tl['total_frames']} != {frame_of(tl['total_sec'])}")
    if abs(tl["video_sec"] - tl["total_frames"] / FPS) > 1e-4:
        errors.append("video_sec != total_frames/FPS")
    if abs(tl.get("gaps_total_sec", -1) - sum(gaps.values())) > 1e-6:
        errors.append(f"gaps_total_sec {tl.get('gaps_total_sec')} != {sum(gaps.values())}")
    if abs(tl.get("head_sec", -1) - head) > 1e-6 or abs(tl.get("tail_sec", -1) - tail) > 1e-6:
        errors.append("head_sec/tail_sec do not match pacing.json")

    # master WAV
    master_sec = None
    if not MASTER.exists():
        errors.append("missing master wav")
    else:
        with wave.open(str(MASTER), "rb") as w:
            if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, 48000):
                errors.append("master wav format mismatch")
            master_sec = w.getnframes() / w.getframerate()
        if abs(master_sec - tl["video_sec"]) > 1 / FPS + 1e-6:
            errors.append(f"master wav duration {master_sec:.4f} != video_sec {tl['video_sec']}")

    # SRT
    srt_ok = SRT.exists()
    blocks = []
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
                errors.append(f"SRT block {i+1} malformed"); continue
            m = ts_re.match(parts[1].strip())
            if not m:
                errors.append(f"SRT block {i+1} bad timecode: {parts[1]!r}"); continue
            a = secs(*m.groups()[:4]); b = secs(*m.groups()[4:])
            if b <= a: errors.append(f"SRT block {i+1} negative/zero span")
            if b - a < 1.0: errors.append(f"SRT block {i+1} shorter than 1.0 s")
            if prev is not None and a < prev - 1e-6: errors.append(f"SRT block {i+1} overlaps previous")
            prev = b
            e = entries[i]
            if abs(a - e["start_sec"]) > 0.002 or abs(b - e["end_sec"]) > 0.002:
                errors.append(f"SRT block {i+1} timecode does not match speech interval")
            # a cue must not extend into the gap after this line
            if b > e["end_sec"] + 0.002:
                errors.append(f"SRT block {i+1} extends into the gap")
            sub = " ".join(parts[2:]).strip()
            if sub != lines[i]["subtitle_text"]:
                errors.append(f"SRT block {i+1} text mismatch")
            for row in parts[2:]:
                if len(re.findall(r"[\u4e00-\u9fff]", row)) > 28:
                    errors.append(f"SRT block {i+1} line > 28 CJK chars")
            if len(parts) - 2 > 2:
                errors.append(f"SRT block {i+1} more than 2 lines")

    print("PASS" if not errors else "FAIL")
    print(f"script_version={tl.get('script_version')} pacing_version={tl.get('pacing_version')} lines={len(entries)} "
          f"speech={tl['speech_total_sec']}s gaps={tl.get('gaps_total_sec')}s total={tl['total_sec']}s "
          f"video={tl['video_sec']}s frames={tl['total_frames']} fps={tl['fps']}")
    print(f"master_sec={master_sec} srt={'present' if srt_ok else 'missing'} srt_cues={len(blocks)}")
    for e in errors:
        print("ERROR", e)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
