#!/usr/bin/env python3
"""check_audio.py (M9): verify narration assets, pacing config, listening-status metadata and audio log.

Checks (local machine; temp/ and dist/ are gitignored):
- temp/m4/raw/L01..L13_a.mp3 exist, are mp3 44.1 kHz mono, and their SHA-256 matches docs/09-m4-audio-log.md
- temp/m4/selected/L01..L13.mp3 exist and are byte-identical to the raw takes (selected == raw copy)
- dist/audio/lines/L01..L13_48k.wav exist, PCM s16le 48 kHz mono, duration matches timeline & audio log
- dist/audio/vanadium_voiceover_48k_mono.wav exists, 48 kHz mono, duration == timeline.video_sec
- data/pacing.json valid: head/tail > 0, gaps cover L01..L12 only, total_gap_sec == sum, script_version matches
- data/pronunciation.json: spoken terms stay pending/human_review_required; display-only terms are not_spoken
- docs/12-audio-listening-guide.md exists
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
SCRIPT = ROOT / "data" / "script.json"
PACING = ROOT / "data" / "pacing.json"
PRON = ROOT / "data" / "pronunciation.json"
TIMELINE = ROOT / "data" / "timeline.json"
GUIDE = ROOT / "docs" / "12-audio-listening-guide.md"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def probe(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size,bit_rate", "-show_entries",
         "stream=codec_name,sample_rate,channels,bit_rate", "-of", "json", str(path)],
        capture_output=True, text=True).stdout
    return json.loads(out)


def main() -> int:
    errors: list[str] = []
    script = json.loads(SCRIPT.read_text(encoding="utf-8"))
    tl = json.loads(TIMELINE.read_text(encoding="utf-8"))
    pacing = json.loads(PACING.read_text(encoding="utf-8"))
    pron = json.loads(PRON.read_text(encoding="utf-8"))
    lines = [f"L{i:02d}" for i in range(1, 14)]
    log_text = LOG.read_text(encoding="utf-8") if LOG.exists() else ""
    if not LOG.exists():
        errors.append("docs/09-m4-audio-log.md missing")
    if not GUIDE.exists():
        errors.append("docs/12-audio-listening-guide.md missing")

    stats = {"raw_mp3": 0, "selected_mp3": 0, "line_wav": 0, "hash_in_log": 0, "hash_missing": 0,
             "format_errors": 0, "duration_mismatch": 0, "selected_mismatch": 0}

    # durations in the audio log (column "时长(s)" of the per-line table)
    log_dur = {}
    for m in re.finditer(r"^\|\s*(L\d\d)\s*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|\s*([\d.]+)\s*\|", log_text, re.M):
        log_dur[m.group(1)] = float(m.group(2))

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
            h = sha(raw)
            if h in log_text:
                stats["hash_in_log"] += 1
            else:
                stats["hash_missing"] += 1
                errors.append(f"{lid} sha256 not found in audio log")
        if not sel.exists():
            errors.append(f"missing selected {sel}")
        else:
            stats["selected_mp3"] += 1
            if raw.exists() and sha(sel) != sha(raw):
                stats["selected_mismatch"] += 1
                errors.append(f"{lid} selected mp3 differs from raw take")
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
        if lid in log_dur and abs(log_dur[lid] - dur) > 0.002:
            stats["duration_mismatch"] += 1
            errors.append(f"{lid} audio log duration {log_dur[lid]} != wav {dur:.4f}")

    # master wav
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
        if abs(master_sec - tl["video_sec"]) > 1 / 30 + 1e-6:
            errors.append(f"master duration {master_sec} != video_sec {tl['video_sec']}")

    # pacing
    gaps = {g["line_id"]: float(g["gap_after_sec"]) for g in pacing.get("gaps", [])}
    if pacing.get("script_version") != script.get("script_version"):
        errors.append("pacing script_version != script.json")
    if set(gaps) != set(lines[:-1]):
        errors.append(f"pacing gaps must cover L01..L12 exactly, got {sorted(gaps)}")
    if abs(sum(gaps.values()) - float(pacing.get("total_gap_sec", -1))) > 1e-6:
        errors.append(f"pacing total_gap_sec {pacing.get('total_gap_sec')} != sum {sum(gaps.values()):.2f}")
    if any(v < 0.15 or v > 1.5 for v in gaps.values()):
        errors.append(f"pacing gap outside 0.15-1.5 s: {gaps}")
    if float(pacing.get("head_sec", 0)) <= 0 or float(pacing.get("tail_sec", 0)) <= 0:
        errors.append("pacing head_sec/tail_sec must be positive")

    # pronunciation metadata
    spoken = [t for t in pron if t.get("spoken_in_audio") is True]
    display = [t for t in pron if t.get("spoken_in_audio") is False]
    if len(pron) != 17 or len(spoken) + len(display) != 17:
        errors.append(f"pronunciation: expected 17 terms with spoken_in_audio set, got total={len(pron)} spoken={len(spoken)}")
    for t in spoken:
        if t.get("tts_verification_status") != "pending_audio_test" or t.get("audio_review_status") != "human_review_required":
            errors.append(f"{t.get('term_id')}: spoken term must stay pending_audio_test / human_review_required")
    for t in display:
        if t.get("tts_verification_status") != "not_spoken" or t.get("audio_review_status") != "not_applicable_display_only":
            errors.append(f"{t.get('term_id')}: display-only term must be not_spoken / not_applicable_display_only")

    print("PASS" if not errors else "FAIL")
    print(f"lines={len(lines)}")
    print(f"raw_mp3={stats['raw_mp3']} selected_mp3={stats['selected_mp3']} line_wav={stats['line_wav']} hash_in_log={stats['hash_in_log']}")
    print(f"format_errors={stats['format_errors']} duration_mismatch={stats['duration_mismatch']} selected_mismatch={stats['selected_mismatch']} hash_missing={stats['hash_missing']}")
    print(f"master={'present' if master_ok else 'missing'} master_sec={master_sec}")
    print(f"pacing_version={pacing.get('pacing_version')} gaps_total={sum(gaps.values()):.2f}s head={pacing.get('head_sec')} tail={pacing.get('tail_sec')}")
    print(f"pronunciation total={len(pron)} spoken_pending_human_review={len(spoken)} display_only={len(display)}")
    for e in errors:
        print("ERROR", e)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
