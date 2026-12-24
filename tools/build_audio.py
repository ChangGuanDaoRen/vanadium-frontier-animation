#!/usr/bin/env python3
"""Build the combined 48 kHz voiceover WAV, timeline.json and SRT from the 13 per-line WAVs.

Inputs : dist/audio/lines/L01_48k.wav .. L13_48k.wav  (48 kHz mono PCM s16le; already built from
         temp/m4/raw/LXX_a.mp3 in M4 and treated as immutable here)
         data/pacing.json   (D8: head/tail/per-line gaps)
         data/script.json   (v004)
Outputs: dist/audio/vanadium_voiceover_48k_mono.wav
         data/timeline.json
         dist/vanadium-frontier-animation.srt

Only digital silence is inserted between lines; speech samples are never modified, stretched or
re-encoded. Use --force-resample to rebuild the per-line WAVs from the raw MP3s (not needed in M9).
Frame rule: frame = floor(sec * 30 + 0.5), computed once from absolute seconds (no accumulation).
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "temp" / "m4" / "raw"
LINES_WAV = ROOT / "dist" / "audio" / "lines"
OUT_WAV = ROOT / "dist" / "audio" / "vanadium_voiceover_48k_mono.wav"
SCRIPT = ROOT / "data" / "script.json"
PACING = ROOT / "data" / "pacing.json"
TIMELINE = ROOT / "data" / "timeline.json"
SRT = ROOT / "dist" / "vanadium-frontier-animation.srt"

FPS = 30
SR = 48000


def frame_of(sec: float) -> int:
    return int(math.floor(sec * FPS + 0.5))


def resample(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
        "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(dst),
    ]
    subprocess.run(cmd, check=True)


def wav_info(path: Path) -> tuple[int, int, int, int]:
    with wave.open(str(path), "rb") as w:
        return w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()


def srt_ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main() -> None:
    force = "--force-resample" in sys.argv
    script = json.loads(SCRIPT.read_text(encoding="utf-8"))
    pacing = json.loads(PACING.read_text(encoding="utf-8"))
    lines = script["lines"]
    gaps = {g["line_id"]: float(g["gap_after_sec"]) for g in pacing["gaps"]}
    head = float(pacing["head_sec"])
    tail = float(pacing["tail_sec"])

    # 0. sanity: pacing covers all lines except the last
    for line in lines[:-1]:
        if line["line_id"] not in gaps:
            raise SystemExit(f"pacing.json missing gap for {line['line_id']}")
    if lines[-1]["line_id"] in gaps:
        raise SystemExit("pacing.json must not define a gap after the last line (tail_sec covers it)")

    # 1. per-line 48 kHz WAVs: keep existing ones untouched; only build if missing or --force-resample
    meta = {}
    for line in lines:
        lid = line["line_id"]
        dst = LINES_WAV / f"{lid}_48k.wav"
        if force or not dst.exists():
            src = RAW / f"{lid}_a.mp3"
            if not src.exists():
                raise SystemExit(f"missing raw audio: {src}")
            resample(src, dst)
        nch, sw, fr, nfr = wav_info(dst)
        if (nch, sw, fr) != (1, 2, SR):
            raise SystemExit(f"{dst}: unexpected format ch={nch} width={sw} rate={fr}")
        meta[lid] = {"wav": dst, "duration": nfr / fr, "frames": nfr}

    # 2. timeline from real durations + pacing gaps (absolute seconds, rounded once)
    t = head
    entries = []
    for i, line in enumerate(lines):
        lid = line["line_id"]
        dur = meta[lid]["duration"]
        gap = gaps.get(lid, 0.0)
        start, end = t, t + dur
        entries.append({
            "line_id": lid,
            "script_version": script["script_version"],
            "start_sec": round(start, 4),
            "end_sec": round(end, 4),
            "duration_sec": round(dur, 4),
            "gap_after_sec": gap,
            "start_frame": frame_of(start),
            "end_frame": frame_of(end),
            "gap_end_frame": frame_of(end + gap),
            "audio_file": f"L{lid[1:]}_48k.wav",
        })
        t = end + gap if i < len(lines) - 1 else end + tail

    total_sec = t
    total_frames = frame_of(total_sec)
    video_sec = total_frames / FPS
    gaps_total = sum(gaps.values())

    # 3. combined WAV: head silence + line PCM + exact silent gaps + tail silence, padded to total_frames
    chunks = [b"\x00\x00" * int(round(head * SR))]
    for i, line in enumerate(lines):
        lid = line["line_id"]
        with wave.open(str(meta[lid]["wav"]), "rb") as w:
            pcm = w.readframes(w.getnframes())
        if len(pcm) // 2 != meta[lid]["frames"]:
            raise SystemExit(f"{lid}: unexpected pcm length")
        chunks.append(pcm)
        gap = gaps.get(lid, 0.0)
        if gap > 0:
            chunks.append(b"\x00\x00" * int(round(gap * SR)))
    chunks.append(b"\x00\x00" * int(round(tail * SR)))
    pcm_all = b"".join(chunks)
    need = int(round(video_sec * SR))
    have = len(pcm_all) // 2
    if have < need:
        pcm_all += b"\x00\x00" * (need - have)
    elif have > need:
        pcm_all = pcm_all[: need * 2]
    with wave.open(str(OUT_WAV), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm_all)

    timeline = {
        "script_version": script["script_version"],
        "pacing_version": pacing["pacing_version"],
        "pacing_source": "data/pacing.json",
        "decision_id": pacing.get("decision_id"),
        "fps": FPS,
        "sample_rate": SR,
        "channels": 1,
        "head_sec": head,
        "tail_sec": tail,
        "gaps_total_sec": round(gaps_total, 4),
        "speech_total_sec": round(sum(e["duration_sec"] for e in entries), 4),
        "total_sec": round(total_sec, 4),
        "video_sec": round(video_sec, 4),
        "total_frames": total_frames,
        "frame_rule": "frame = floor(sec * 30 + 0.5), computed from absolute seconds (no per-line accumulation)",
        "audio_master": "dist/audio/vanadium_voiceover_48k_mono.wav",
        "lines": entries,
    }
    TIMELINE.write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 4. SRT from subtitle_text and timeline (speech intervals only; gaps have no subtitle)
    blocks = []
    for i, (line, e) in enumerate(zip(lines, entries), 1):
        blocks.append(f"{i}\n{srt_ts(e['start_sec'])} --> {srt_ts(e['end_sec'])}\n{line['subtitle_text']}\n")
    SRT.write_text("\n".join(blocks), encoding="utf-8")

    print(f"lines={len(entries)} speech_total={timeline['speech_total_sec']}s gaps_total={timeline['gaps_total_sec']}s "
          f"total={timeline['total_sec']}s video={timeline['video_sec']}s frames={total_frames}")
    for e, line in zip(entries, lines):
        rate = line["char_count"] / e["duration_sec"]
        print(f"{e['line_id']} {e['start_sec']:7.3f}-{e['end_sec']:7.3f} dur={e['duration_sec']:6.3f} gap={e['gap_after_sec']:4.2f} "
              f"f={e['start_frame']:4d}-{e['end_frame']:4d} chars={line['char_count']:2d} rate={rate:.2f}c/s")


if __name__ == "__main__":
    main()
