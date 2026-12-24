#!/usr/bin/env python3
"""check_final_assets.py: final delivery checks for HTML / MP4 / WAV / SRT / data + SHA-256 manifest.

Exit 0 PASS, 1 FAIL. Prints a manifest of SHA-256 hashes for the delivered files.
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
HTML = ROOT / "index.html"
MP4 = ROOT / "dist" / "vanadium-frontier-animation.mp4"
WAV = ROOT / "dist" / "audio" / "vanadium_voiceover_48k_mono.wav"
SRT = ROOT / "dist" / "vanadium-frontier-animation.srt"
TIMELINE = ROOT / "data" / "timeline.json"
STORYBOARD = ROOT / "data" / "storyboard.json"
PACING = ROOT / "data" / "pacing.json"
LINES_DIR = ROOT / "dist" / "audio" / "lines"
SUMS = ROOT / "dist" / "SHA256SUMS.txt"
ZIP = ROOT / "dist" / "release" / "vanadium-frontier-animation-v1.0.0.zip"
DOCS_REQUIRED = [
    "README.md", "docs/12-audio-listening-guide.md", "docs/13-classroom-playback-guide.md",
    "docs/12-m9-release-report.md", "docs/11-production-qa-report.md",
]

STATIC_RULES = [
    (r"<img\b", "<img> tag"),
    (r"<(video|audio|source|picture|object|embed|iframe)\b", "media / embed tag"),
    (r"<link\b[^>]*rel=[\"']?(stylesheet|preload|icon)", "<link> external resource"),
    (r"<script\b[^>]*\bsrc=", "external <script src>"),
    (r"data:(image|audio|video|font|application)/", "embedded data: URI"),
    (r"url\(\s*['\"]?(?!#)[^)'\"\s]+", "CSS url(...)"),
    (r"@import\b", "CSS @import"),
    (r"@font-face\b", "@font-face"),
    (r"\b(fetch|XMLHttpRequest|importScripts)\s*\(", "network call"),
    (r"\bnew\s+(Image|Audio|FontFace)\s*\(", "new Image/Audio/FontFace"),
    (r"\bimport\s*\(\s*['\"]", "dynamic import"),
    (r"['\"][^'\"\s]+\.(png|jpe?g|gif|webp|avif|svg|mp4|webm|mov|mp3|wav|ogg|m4a|woff2?|ttf|otf|json)['\"]", "file reference"),
    (r"[A-Za-z0-9+/]{400,}={0,2}", "long base64-like blob"),
]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def probe(p: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration,size,bit_rate", "-show_entries",
                          "stream=index,codec_name,codec_type,width,height,r_frame_rate,avg_frame_rate,pix_fmt,sample_rate,channels,channel_layout",
                          "-of", "json", str(p)], capture_output=True, text=True).stdout
    return json.loads(out)


def main() -> int:
    errors: list[str] = []
    stats: dict[str, object] = {}
    manifest: list[tuple[str, str]] = []

    # HTML
    if not HTML.exists():
        errors.append("missing index.html")
    else:
        src = HTML.read_text(encoding="utf-8")
        hits = []
        for pat, what in STATIC_RULES:
            for m in re.finditer(pat, src):
                hits.append(f"{what}: {m.group(0)[:50]}")
        stats["html_kb"] = round(len(src.encode("utf-8")) / 1024, 1)
        stats["html_static_hits"] = len(hits)
        if hits:
            errors.extend("HTML " + h for h in hits[:10])
        for needle in ("window.draw", "window.FRAMES", "window.FPS", "window.CUES", "window.LAYOUT"):
            if needle not in src:
                errors.append(f"HTML missing contract token {needle}")
        manifest.append(("index.html", sha(HTML)))

    # MP4
    if not MP4.exists():
        errors.append("missing mp4")
    else:
        j = probe(MP4)
        v = next(s for s in j["streams"] if s["codec_type"] == "video")
        a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
        stats["mp4_duration"] = float(j["format"]["duration"])
        stats["mp4_size_mb"] = round(int(j["format"]["size"]) / 1048576, 2)
        if v["codec_name"] != "h264": errors.append(f"mp4 video codec {v['codec_name']}")
        if (v["width"], v["height"]) != (1920, 1080): errors.append(f"mp4 size {v['width']}x{v['height']}")
        if v["pix_fmt"] != "yuv420p": errors.append(f"mp4 pix_fmt {v['pix_fmt']}")
        if v["r_frame_rate"] != "30/1": errors.append(f"mp4 fps {v['r_frame_rate']}")
        if not a:
            errors.append("mp4 has no audio stream")
        else:
            if a["codec_name"] != "aac": errors.append(f"mp4 audio codec {a['codec_name']}")
            if a["sample_rate"] != "48000": errors.append(f"mp4 audio rate {a['sample_rate']}")
            if a["channels"] != 1: errors.append(f"mp4 audio channels {a['channels']}")
        tl = json.loads(TIMELINE.read_text(encoding="utf-8"))
        if abs(float(j["format"]["duration"]) - tl["video_sec"]) > 0.05:
            errors.append(f"mp4 duration {j['format']['duration']} != video_sec {tl['video_sec']}")
        # faststart: moov atom before mdat
        head = MP4.read_bytes()[:4_000_000]
        mo, md = head.find(b"moov"), head.find(b"mdat")
        stats["mp4_faststart"] = bool(0 <= mo < md)
        if not (0 <= mo < md):
            errors.append("moov atom not before mdat (faststart missing)")
        manifest.append(("dist/vanadium-frontier-animation.mp4", sha(MP4)))

    # WAV master
    if not WAV.exists():
        errors.append("missing wav master")
    else:
        with wave.open(str(WAV), "rb") as w:
            nch, sw, fr, nfr = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        stats["wav_sec"] = round(nfr / fr, 4)
        stats["wav_format"] = f"ch={nch} width={sw} rate={fr}"
        if (nch, sw, fr) != (1, 2, 48000):
            errors.append(f"wav format ch={nch} width={sw} rate={fr}")
        tl = json.loads(TIMELINE.read_text(encoding="utf-8"))
        if abs(nfr / fr - tl["video_sec"]) > 1 / 30:
            errors.append(f"wav duration {nfr / fr} != video_sec {tl['video_sec']}")
        manifest.append(("dist/audio/vanadium_voiceover_48k_mono.wav", sha(WAV)))
        for p in sorted(LINES_DIR.glob("L*_48k.wav")):
            manifest.append((f"dist/audio/lines/{p.name}", sha(p)))

    # SRT
    if not SRT.exists():
        errors.append("missing srt")
    else:
        blocks = re.split(r"\n\s*\n", SRT.read_text(encoding="utf-8").strip())
        stats["srt_cues"] = len(blocks)
        if len(blocks) != 13:
            errors.append(f"srt cue count {len(blocks)}")
        manifest.append(("dist/vanadium-frontier-animation.srt", sha(SRT)))

    # data files
    for name, p in (("data/timeline.json", TIMELINE), ("data/storyboard.json", STORYBOARD), ("data/pacing.json", PACING)):
        if not p.exists():
            errors.append(f"missing {name}")
        else:
            json.loads(p.read_text(encoding="utf-8"))
            manifest.append((name, sha(p)))

    # required docs
    for rel in DOCS_REQUIRED:
        if not (ROOT / rel).exists():
            errors.append(f"missing {rel}")

    # release zip: exists, CRC ok, contents match sources, has SHA256SUMS.txt
    zip_ok = ZIP.exists()
    stats["zip_present"] = zip_ok
    if zip_ok:
        import zipfile
        with zipfile.ZipFile(ZIP, "r") as z:
            bad = z.testzip()
            if bad is not None:
                errors.append(f"zip CRC failure: {bad}")
            names = z.namelist()
            root_dir = "vanadium-frontier-animation-v1.0.0/"
            want = {
                root_dir + "README.txt": ROOT / "tools" / "release_readme.txt",
                root_dir + "index.html": HTML,
                root_dir + "vanadium-frontier-animation.mp4": MP4,
                root_dir + "vanadium-frontier-animation.srt": SRT,
                root_dir + "audio/vanadium_voiceover_48k_mono.wav": WAV,
            }
            for arc, src in want.items():
                if arc not in names:
                    errors.append(f"zip missing entry {arc}")
                    continue
                if hashlib.sha256(z.read(arc)).hexdigest() != sha(src):
                    errors.append(f"zip entry hash mismatch {arc}")
            if (root_dir + "SHA256SUMS.txt") not in names:
                errors.append("zip missing SHA256SUMS.txt")
        stats["zip_size_mb"] = round(ZIP.stat().st_size / 1048576, 2)
        stats["zip_sha256"] = sha(ZIP)[:16] + "…"
        stats["zip_entries"] = len(names)
        manifest.append(("dist/release/vanadium-frontier-animation-v1.0.0.zip", sha(ZIP)))
    else:
        errors.append(f"missing release zip {ZIP}")

    # write manifest
    lines = [f"{h}  {n}" for n, h in manifest]
    SUMS.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("PASS" if not errors else "FAIL")
    for k, v in stats.items():
        print(f"{k}={v}")
    print(f"manifest_files={len(manifest)} -> dist/SHA256SUMS.txt")
    for n, h in manifest:
        print(f"{h}  {n}")
    for e in errors:
        print("ERROR", e)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
