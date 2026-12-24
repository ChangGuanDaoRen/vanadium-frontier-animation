#!/usr/bin/env python3
"""check_final_assets.py (M10): final delivery checks for HTML / MP4 / WAV / SRT / handout / ZIP / release metadata.

Reads data/release.json as the single version source. Exit 0 PASS, 1 FAIL.
Prints a SHA-256 manifest (written to dist/SHA256SUMS.txt).
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import release_zip  # noqa: E402
import quality_metrics  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "index.html"
MP4 = ROOT / "dist" / "vanadium-frontier-animation.mp4"
WAV = ROOT / "dist" / "audio" / "vanadium_voiceover_48k_mono.wav"
SRT = ROOT / "dist" / "vanadium-frontier-animation.srt"
TIMELINE = ROOT / "data" / "timeline.json"
STORYBOARD = ROOT / "data" / "storyboard.json"
PACING = ROOT / "data" / "pacing.json"
RELEASE = ROOT / "data" / "release.json"
MANIFEST_REVIEW = ROOT / "data" / "audio-review-manifest.json"
LINES_DIR = ROOT / "dist" / "audio" / "lines"
SUMS = ROOT / "dist" / "SHA256SUMS.txt"
HANDOUT_HTML = ROOT / "dist" / "handout" / "classroom-handout.html"
HANDOUT_PDF = ROOT / "dist" / "handout" / "classroom-handout.pdf"
REFERENCES_TXT = ROOT / "tools" / "release_REFERENCES.txt"

REQUIRED_FILES = [
    "README.md", "docs/12-audio-listening-guide.md", "docs/13-classroom-playback-guide.md",
    "docs/14-reference-and-evidence-sheet.md", "docs/15-classroom-one-page-handout.md",
    "docs/16-classroom-rehearsal-checklist.md", "docs/17-m10-release-and-acceptance-report.md",
    "docs/18-m11-final-acceptance-hardening-report.md", "docs/20-human-acceptance-runbook.md",
    "docs/21-m12-release-integrity-and-final-handoff-report.md",
    "docs/11-production-qa-report.md", "docs/12-m9-release-report.md",
    "reports/m10-baseline-audit.md", "data/release.json", "data/audio-review-manifest.json",
    "tools/audio-review.html", "tools/audio_review_server.py", "tools/apply_audio_review.py",
    "tools/audio_review_lib.py", "tools/quality_metrics.py", "tools/release_state.py",
    "tools/update_release_status.py", "tools/check_release_state.py", "tools/classroom_preflight.py",
    "tools/release_readme.txt", "tools/release_REFERENCES.txt", "tools/release_zip.py",
    "tools/final_probe_check.mjs", "tools/test_audio_review_browser.mjs", "tools/test_render_color_metadata.mjs",
    "tests/test_audio_review.py", "tests/test_audio_review_server.py",
    "tests/test_handout_evidence.py", "tests/test_quality_metrics.py", "tests/test_release_assets.py",
    "tests/test_release_zip.py", "tests/test_release_transaction.py", "tests/test_release_state_atomic.py",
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
                          "stream=index,codec_name,codec_type,width,height,r_frame_rate,avg_frame_rate,pix_fmt,"
                          "color_range,color_space,color_primaries,color_transfer,sample_rate,channels,channel_layout,nb_frames,duration",
                          "-of", "json", str(p)], capture_output=True, text=True).stdout
    return json.loads(out)


def pdf_pages(p: Path) -> int:
    text = p.read_bytes().decode("latin1", errors="ignore")
    counts = [int(m.group(1)) for m in re.finditer(r"/Count\s+(\d+)", text)]
    return max(counts) if counts else 0


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    stats: dict[str, object] = {}
    manifest: list[tuple[str, str]] = []

    for rel in REQUIRED_FILES:
        if not (ROOT / rel).exists():
            errors.append(f"missing required file {rel}")

    release = json.loads(RELEASE.read_text(encoding="utf-8")) if RELEASE.exists() else {}
    version = release.get("release_version", "")
    zip_path = ROOT / release.get("zip_path", "dist/release/vanadium-frontier-animation-v1.0.1.zip")
    stats["release_version"] = version
    if not version:
        errors.append("data/release.json missing release_version")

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
    tl = json.loads(TIMELINE.read_text(encoding="utf-8"))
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
        for key in ("color_range", "color_space", "color_primaries", "color_transfer"):
            want = "tv" if key == "color_range" else "bt709"
            if v.get(key) != want:
                errors.append(f"mp4 {key} is {v.get(key)!r}, expected {want!r}")
        stats["mp4_color"] = f"{v.get('color_range')}/{v.get('color_space')}/{v.get('color_primaries')}/{v.get('color_transfer')}"
        if Number := v.get("nb_frames"):
            if int(Number) != int(tl["total_frames"]):
                errors.append(f"mp4 nb_frames {Number} != timeline total_frames {tl['total_frames']}")
        else:
            errors.append("mp4 nb_frames missing")
        if not a:
            errors.append("mp4 has no audio stream")
        else:
            if a["codec_name"] != "aac": errors.append(f"mp4 audio codec {a['codec_name']}")
            if a["sample_rate"] != "48000": errors.append(f"mp4 audio rate {a['sample_rate']}")
            if a["channels"] != 1: errors.append(f"mp4 audio channels {a['channels']}")
            if abs(float(a.get("duration", 0)) - tl["video_sec"]) > 0.06:
                errors.append(f"mp4 audio duration {a.get('duration')} != video_sec {tl['video_sec']}")
        if abs(float(j["format"]["duration"]) - tl["video_sec"]) > 0.05:
            errors.append(f"mp4 duration {j['format']['duration']} != video_sec {tl['video_sec']}")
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
    for name, p in (("data/timeline.json", TIMELINE), ("data/storyboard.json", STORYBOARD),
                    ("data/pacing.json", PACING), ("data/release.json", RELEASE),
                    ("data/audio-review-manifest.json", MANIFEST_REVIEW)):
        if not p.exists():
            errors.append(f"missing {name}")
        else:
            json.loads(p.read_text(encoding="utf-8"))
            manifest.append((name, sha(p)))

    # handout + references
    for name, p in (("dist/handout/classroom-handout.html", HANDOUT_HTML),
                    ("dist/handout/classroom-handout.pdf", HANDOUT_PDF),
                    ("docs/14-reference-and-evidence-sheet.md", ROOT / "docs/14-reference-and-evidence-sheet.md"),
                    ("docs/15-classroom-one-page-handout.md", ROOT / "docs/15-classroom-one-page-handout.md"),
                    ("tools/release_REFERENCES.txt", REFERENCES_TXT)):
        if not p.exists():
            errors.append(f"missing {name}")
        else:
            manifest.append((name, sha(p)))
    if HANDOUT_PDF.exists():
        pages = pdf_pages(HANDOUT_PDF)
        stats["handout_pdf_pages"] = pages
        if pages != 1:
            errors.append(f"handout PDF pages {pages} != 1")
    if REFERENCES_TXT.exists():
        refs = REFERENCES_TXT.read_text(encoding="utf-8")
        for needle in ("S-001", "S-002", "S-003", "10.1007/s12209-025-00435-3", "10.1002/adma.202402090", "10.1007/s40820-025-01736-x"):
            if needle not in refs:
                errors.append(f"REFERENCES missing {needle}")
        if "S-004" in refs:
            errors.append("REFERENCES must not include unverified S-004")
        for bad in ("质子电导率 0.015", "简单筛分已经证明"):
            if bad in refs:
                errors.append(f"REFERENCES contains forbidden claim {bad}")

    # README / version consistency
    if (ROOT / "README.md").exists():
        rd = (ROOT / "README.md").read_text(encoding="utf-8")
        if version and version not in rd:
            errors.append(f"README.md does not mention current release {version}")
    if (ROOT / "tools/release_readme.txt").exists():
        if version and version not in (ROOT / "tools/release_readme.txt").read_text(encoding="utf-8"):
            errors.append("release_readme.txt does not mention current release version")

    # release zip (single shared validation contract: tools/release_zip.py; no extraction)
    zip_ok = zip_path.exists()
    stats["zip_present"] = zip_ok
    if zip_ok:
        sources = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))
        pron = json.loads((ROOT / "data" / "pronunciation.json").read_text(encoding="utf-8"))
        metrics = quality_metrics.compute_files(ROOT)
        src_map = {
            "README.txt": ROOT / "tools" / "release_readme.txt",
            "vanadium-frontier-animation.mp4": MP4,
            "vanadium-frontier-animation.srt": SRT,
            "index.html": HTML,
            "REFERENCES.txt": REFERENCES_TXT,
            "CLASSROOM-HANDOUT.pdf": HANDOUT_PDF,
            "audio/vanadium_voiceover_48k_mono.wav": WAV,
        }
        expected_hashes = {rel: sha(src) for rel, src in src_map.items() if src.exists()}
        zres = release_zip.validate_release_zip(zip_path, release, sources=sources, expected_hashes=expected_hashes,
                                                pron=pron, metrics=metrics)
        stats["zip_entries"] = zres["entries"]
        stats["zip_crc_ok"] = zres["crc_ok"]
        stats["zip_sums_ok"] = zres.get("sums_ok")
        errors.extend(zres["errors"])
        stats["zip_size_mb"] = round(zip_path.stat().st_size / 1048576, 2)
        stats["zip_sha256"] = sha(zip_path)
        manifest.append((release.get("zip_path", "dist/release/" + zip_path.name), sha(zip_path)))
        # previous releases must exist and keep their recorded hashes
        for prev in release.get("previous_releases", []):
            pp = ROOT / prev.get("zip_path", "")
            if not pp.exists():
                errors.append(f"previous release zip missing: {prev.get('zip_path')}")
            elif prev.get("zip_sha256") and sha(pp) != prev["zip_sha256"]:
                errors.append(f"previous release zip hash changed: {prev.get('zip_path')}")
    else:
        errors.append(f"missing release zip {zip_path}")

    # Manifest is only written when EVERY asset check passed; otherwise keep the previous valid manifest
    # and put a debug copy under temp/ (never masquerading as the official manifest).
    stats["manifest_files"] = len(manifest)
    if not errors and manifest:
        release_zip.atomic_write_text(SUMS, "\n".join(f"{h}  {n}" for n, h in manifest) + "\n")
    elif errors or not manifest:
        try:
            dbg = ROOT / "temp" / "m12-failed-manifest.txt"
            dbg.parent.mkdir(parents=True, exist_ok=True)
            release_zip.atomic_write_text(dbg, "\n".join(f"{h}  {n}" for n, h in manifest) + "\n")
        except OSError:
            pass

    print("PASS" if not errors else "FAIL")
    for k, v in stats.items():
        print(f"{k}={v}")
    for n, h in manifest:
        print(f"{h}  {n}")
    for w in warnings:
        print("WARNING", w)
    for e in errors:
        print("ERROR", e)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
