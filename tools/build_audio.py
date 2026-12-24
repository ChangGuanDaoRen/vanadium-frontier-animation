#!/usr/bin/env python3
"""Build 48 kHz line WAVs, combined voiceover WAV, timeline.json and SRT.

Inputs : temp/m4/raw/L01_a.mp3 .. L13_a.mp3 (raw 44.1 kHz MP3 from Fish Audio)
         data/script.json (v004)
Outputs: dist/audio/lines/L01_48k.wav .. L13_48k.wav  (48 kHz mono PCM s16le)
         dist/audio/vanadium_voiceover_48k_mono.wav   (head 0.8s, gaps 0.25s, tail 0.8s)
         data/timeline.json
         dist/vanadium-frontier-animation.srt

All durations come from the decoded 48 kHz files (real audio), never from text estimates.
Frame rule: frame = floor(sec * 30 + 0.5) (round half up), computed once from real seconds
so errors do not accumulate per line.
"""

from __future__ import annotations

import json
import math
import subprocess
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "temp" / "m4" / "raw"
LINES_WAV = ROOT / "dist" / "audio" / "lines"
OUT_WAV = ROOT / "dist" / "audio" / "vanadium_voiceover_48k_mono.wav"
SCRIPT = ROOT / "data" / "script.json"
TIMELINE = ROOT / "data" / "timeline.json"
SRT = ROOT / "dist" / "vanadium-frontier-animation.srt"

FPS = 30
SR = 48000
HEAD = 0.8
GAP = 0.25
TAIL = 0.8


def frame_of(sec: float) -> int:
    return int(math.floor(sec * FPS + 0.5))


def resample(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
        "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(dst),
    ]
    subprocess.run(cmd, check=True)


def wav_info(path: Path) -> tuple[int, int, int, float]:
    with wave.open(str(path), "rb") as w:
        nch, sw, fr, nfr = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
    return nch, sw, fr, nfr / fr


def srt_ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main() -> None:
    script = json.loads(SCRIPT.read_text(encoding="utf-8"))
    lines = script["lines"]

    # 1. resample each raw mp3 to 48 kHz mono PCM
    meta = {}
    for line in lines:
        lid = line["line_id"]
        src = RAW / f"{lid}_a.mp3"
        dst = LINES_WAV / f"{lid}_48k.wav"
        if not src.exists():
            raise SystemExit(f"missing raw audio: {src}")
        resample(src, dst)
        nch, sw, fr, dur = wav_info(dst)
        if (nch, sw, fr) != (1, 2, SR):
            raise SystemExit(f"{dst}: unexpected format ch={nch} width={sw} rate={fr}")
        meta[lid] = {"wav": dst, "duration": dur}

    # 2. timeline from real durations
    t = HEAD
    entries = []
    for i, line in enumerate(lines):
        lid = line["line_id"]
        dur = meta[lid]["duration"]
        start, end = t, t + dur
        entries.append({
            "line_id": lid,
            "script_version": script["script_version"],
            "start_sec": round(start, 4),
            "end_sec": round(end, 4),
            "duration_sec": round(dur, 4),
            "start_frame": frame_of(start),
            "end_frame": frame_of(end),
            "audio_file": f"L{lid[1:]}_48k.wav",
        })
        t = end + (GAP if i < len(lines) - 1 else TAIL)

    total_sec = t
    total_frames = frame_of(total_sec)
    video_sec = total_frames / FPS

    # 3. combined WAV: head silence + lines + 0.25 s gaps + tail silence, padded to total_frames
    chunks = []
    head_n = int(round(HEAD * SR))
    chunks.append(b"\x00\x00" * head_n)
    for i, line in enumerate(lines):
        lid = line["line_id"]
        with wave.open(str(meta[lid]["wav"]), "rb") as w:
            chunks.append(w.readframes(w.getnframes()))
        if i < len(lines) - 1:
            chunks.append(b"\x00\x00" * int(round(GAP * SR)))
    chunks.append(b"\x00\x00" * int(round(TAIL * SR)))
    pcm = b"".join(chunks)
    need = int(round(video_sec * SR))
    have = len(pcm) // 2
    if have < need:
        pcm += b"\x00\x00" * (need - have)
    elif have > need:
        pcm = pcm[: need * 2]
    with wave.open(str(OUT_WAV), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)

    timeline = {
        "script_version": script["script_version"],
        "fps": FPS,
        "sample_rate": SR,
        "channels": 1,
        "head_sec": HEAD,
        "gap_sec": GAP,
        "tail_sec": TAIL,
        "speech_total_sec": round(sum(e["duration_sec"] for e in entries), 4),
        "total_sec": round(total_sec, 4),
        "video_sec": round(video_sec, 4),
        "total_frames": total_frames,
        "frame_rule": "frame = floor(sec * 30 + 0.5), computed from absolute seconds (no per-line accumulation)",
        "audio_master": "dist/audio/vanadium_voiceover_48k_mono.wav",
        "lines": entries,
    }
    TIMELINE.write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 4. SRT from subtitle_text and timeline
    blocks = []
    for i, (line, e) in enumerate(zip(lines, entries), 1):
        blocks.append(f"{i}\n{srt_ts(e['start_sec'])} --> {srt_ts(e['end_sec'])}\n{line['subtitle_text']}\n")
    SRT.write_text("\n".join(blocks), encoding="utf-8")

    print(f"lines={len(entries)} speech_total={timeline['speech_total_sec']}s total={timeline['total_sec']}s video={timeline['video_sec']}s frames={total_frames}")
    for e, line in zip(entries, lines):
        rate = line["char_count"] / e["duration_sec"]
        print(f"{e['line_id']} {e['start_sec']:7.3f}-{e['end_sec']:7.3f} dur={e['duration_sec']:6.3f} f={e['start_frame']:4d}-{e['end_frame']:4d} chars={line['char_count']:2d} rate={rate:.2f}c/s")


if __name__ == "__main__":
    main()
