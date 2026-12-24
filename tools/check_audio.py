#!/usr/bin/env python3
"""check_audio.py: verify M4 narration audio assets and log.

Checks (local machine, dist/ + temp/ are gitignored):
- temp/m4/raw/L01..L13_a.mp3 exist and are 44.1 kHz mono mp3
- temp/m4/selected/L01..L13.mp3 exist (copies)
- dist/audio/lines/L01..L13_48k.wav exist, PCM s16le 48 kHz mono
- dist/audio/vanadium_voiceover_48k_mono.wav exists and matches timeline total
- docs/09-m4-audio-log.md lists every line and its SHA-256
Exit 0 PASS, 1 FAIL.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "temp" / "m4" / "raw"
SEL = ROOT / "temp" / "m4" / "selected"
LINES = ROOT / "dist" / "audio" / "lines"
MASTER = ROOT / "dist" / "audio" / "vanadium_voiceover_48k_mono.wav"
LOG = ROOT / "docs" / "09-m4-audio-log.md"
TIMELINE = ROOT / "data" / "timeline.json"


def probe(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size,bit_rate", "-show_entries",
         "stream=codec_name,sample_rate,channels,bit_rate", "-of", "json", str(path)],
        capture_output=True, text=True).stdout
    return json.loads(out)


def main() -> int:
    errors: list[str] = []
    lines = [f"L{i:02d}" for i in range(1, 14)]
    tl = json.loads(TIMELINE.read_text(encoding="utf-8"))
    log_text = LOG.read_text(encoding="utf-8") if LOG.exists() else ""
    if not LOG.exists():
        errors.append("docs/09-m4-audio-log.md missing")

    stats = {"raw_mp3": 0, "selected_mp3": 0, "line_wav": 0, "hash_missing": 0, "format_errors": 0, "duration_mismatch": 0}
    for lid in lines:
        raw = RAW / f"{lid}_a.mp3"
        sel = SEL / f"{lid}.mp3"
        wav = LINES / f"{lid}_48k.wav"
        if not raw.exists():
            errors.append(f"missing raw {raw}")
        else:
            stats["raw_mp3"] += 1
            j = probe(raw)
            st = j["streams"][0]
            if st["codec_name"] != "mp3" or int(st["sample_rate"]) != 44100 or st["channels"] != 1:
                stats["format_errors"] += 1
                errors.append(f"{lid} raw format unexpected: {st}")
            sha = hashlib.sha256(raw.read_bytes()).hexdigest()
            if sha[:16] not in log_text:
                stats["hash_missing"] += 1
                errors.append(f"{lid} sha256 prefix {sha[:16]} not found in audio log")
        if not sel.exists():
            errors.append(f"missing selected {sel}")
        else:
            stats["selected_mp3"] += 1
        if not wav.exists():
            errors.append(f"missing line wav {wav}")
            continue
        stats["line_wav"] += 1
        with wave.open(str(wav), "rb") as w:
            nch, sw, fr, nfr = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        if (nch, sw, fr) != (1, 2, 48000):
            stats["format_errors"] += 1
            errors.append(f"{lid} wav format unexpected: ch={nch} width={sw} rate={fr}")
        dur = nfr / fr
        e = next((x for x in tl["lines"] if x["line_id"] == lid), None)
        if e is None or abs(e["duration_sec"] - dur) > 0.002:
            stats["duration_mismatch"] += 1
            errors.append(f"{lid} timeline duration {e and e['duration_sec']} != wav {dur:.4f}")

    master_ok = MASTER.exists()
    master_sec = None
    if not master_ok:
        errors.append(f"missing master {MASTER}")
    else:
        with wave.open(str(MASTER), "rb") as w:
            nch, sw, fr, nfr = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        master_sec = nfr / fr
        if (nch, sw, fr) != (1, 2, 48000):
            errors.append(f"master format unexpected: ch={nch} width={sw} rate={fr}")
        if abs(master_sec - tl["video_sec"]) > 1.0 / 30:
            errors.append(f"master duration {master_sec} != video_sec {tl['video_sec']}")

    print("PASS" if not errors else "FAIL")
    print(f"lines={len(lines)}")
    print(f"raw_mp3={stats['raw_mp3']} selected_mp3={stats['selected_mp3']} line_wav={stats['line_wav']}")
    print(f"format_errors={stats['format_errors']} duration_mismatch={stats['duration_mismatch']} hash_missing={stats['hash_missing']}")
    print(f"master={'present' if master_ok else 'missing'} master_sec={master_sec}")
    for e in errors:
        print("ERROR", e)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
