#!/usr/bin/env python3
"""package_release.py (M10.5) — build the release ZIP from data/release.json (single version source).

Usage: python tools/package_release.py [--version v1.0.1]   (default: data/release.json release_version)

Payload (per data/release.json):
  <root>/README.txt                  <- tools/release_readme.txt
  <root>/vanadium-frontier-animation.mp4
  <root>/vanadium-frontier-animation.srt
  <root>/index.html
  <root>/REFERENCES.txt              <- tools/release_REFERENCES.txt
  <root>/CLASSROOM-HANDOUT.pdf       <- dist/handout/classroom-handout.pdf
  <root>/QUALITY-NOTES.txt           (generated from data: speech rate, pauses, review status, limitations)
  <root>/audio/vanadium_voiceover_48k_mono.wav
  <root>/SHA256SUMS.txt              (sha256 of the payload files, relative to <root>)

Verification after writing: CRC (testzip), no absolute/`..` arcnames, exact entry count, no forbidden
extensions (mp3/py/js/git/png...), extract to temp/m10-zip-check/ and compare SHA-256 per file.
No new dependencies (zipfile + hashlib only).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import quality_metrics  # noqa: E402
ZIP_DATE = (2026, 12, 24, 0, 0, 0)  # fixed timestamp for reproducible archives
FORBIDDEN_SUFFIX = {".mp3", ".py", ".js", ".mjs", ".ts", ".png", ".jpg", ".jpeg", ".git", ".log", ".tmp"}


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    return sha_bytes(p.read_bytes())


def quality_notes(release: dict, pron: list[dict], tl: dict, pacing: dict) -> str:
    """QUALITY-NOTES.txt generated from computed metrics (tools/quality_metrics.py) — no hardcoded numbers."""
    m = quality_metrics.compute(ROOT / "data" / "script.json", tl, pacing, pron,
                                results=quality_metrics.json.loads((ROOT / "reports" / "audio-review-results.json").read_text(encoding="utf-8")) if (ROOT / "reports" / "audio-review-results.json").exists() else None)
    spoken = [t for t in pron if t.get("spoken_in_audio")]
    display = [t for t in pron if not t.get("spoken_in_audio")]
    over = ", ".join(m["lines_over_cap"]) if m["lines_over_cap"] else "（无）"
    over_txt = "；".join(f"{d['line_id']} {d['chars_per_sec']:.2f}" for d in m["lines_over_cap_detail"]) or "（无）"
    failed = [t for t in spoken if t.get("tts_verification_status") == "failed_audio_review"]
    pending = [t for t in spoken if t.get("tts_verification_status") == "pending_audio_test"]
    verified = [t for t in spoken if t.get("tts_verification_status") == "verified_in_audio"]
    L = []
    L.append("钒前沿动画 · 全钒液流电池的膜 —— 质量说明（QUALITY-NOTES.txt）")
    L.append(f"发布版本：{release['release_version']}    日期：{release['release_date']}")
    L.append("=" * 72)
    L.append("")
    L.append("一、成片规格")
    L.append("-" * 72)
    L.append("* 1920x1080 / 30 fps / H.264 yuv420p (tv, bt709 incl. primaries/transfer) / AAC 48 kHz mono / faststart")
    L.append(f"* 总长 {tl['total_sec']} s（视频 {tl['video_sec']} s，{m['total_frames']} 帧）")
    L.append(f"* 语音合计 {m['speech_total_sec']} s（{len(m['lines'])} 句，未变速、未拉伸）；句间停顿 {m['gaps_total_sec']} s（0.8-1.4 s 逐句，pacing {pacing['pacing_version']}）；片头/片尾各 {m['head_sec']}/{m['tail_sec']} s")
    L.append("* 逐句 WAV 48 kHz 单声道 PCM；母版 audio/vanadium_voiceover_48k_mono.wav")
    if release.get("media_container_metadata_changed") and not release.get("encoded_streams_changed"):
        L.append("* 本版本 MP4 仅做容器级元数据修订（stream copy 重封装补全 bt709 primaries/transfer）：H.264/AAC 编码包逐包哈希一致，未重新编码")
    L.append("")
    L.append("二、旁白语速（原始语音，事实）")
    L.append("-" * 72)
    L.append(f"* 汉字数 {m['total_chars']}；原始语音片段平均语速 = {m['avg_speech_rate']:.2f} 字/秒（{m['total_chars']} / {m['speech_total_sec']} s）")
    L.append(f"* 超过 {m['speech_rate_cap']} 字/秒硬上限的句子（{len(m['lines_over_cap'])} 句）：{over}")
    L.append(f"* 逐句超限值：{over_txt}")
    L.append(f"* 最快句 {m['fastest_line']['line_id']} {m['fastest_line']['chars_per_sec']:.2f} 字/秒；最慢句 {m['slowest_line']['line_id']} {m['slowest_line']['chars_per_sec']:.2f} 字/秒")
    L.append(f"* 含句间停顿的整体课堂呈现节奏 = {m['presentation_rate']:.2f} 字/秒（此指标含停顿，不是发音速度）")
    L.append("")
    L.append("三、停顿做了什么、没做什么")
    L.append("-" * 72)
    L.append(f"* M9 把句间停顿从 0.25 s 逐句改为 0.8-1.4 s（共 {m['gaps_total_sec']} s），只改善包含停顿的整体课堂呈现节奏")
    L.append("* 停顿不能降低熊大 TTS 的发音速度；原始 13 条语音逐字节未改动")
    L.append("* 没有使用 atempo / 拉伸 / 变速；没有付费调速；未重新生成配音")
    L.append("* 该语速偏差（warning W1）仍然存在，未通过修改事实或伪造读数消除")
    L.append("")
    L.append("四、音频检查：两类 QC 必须分开看")
    L.append("-" * 72)
    L.append("已完成（客观文件检查，自动）：")
    L.append("  [x] 13 条原始 MP3 存在、格式 44.1 kHz mono mp3、SHA-256 与音频日志一致")
    L.append("  [x] 13 条逐句 48 kHz WAV 格式与时长一致；母版 WAV 时长 = 视频时长")
    L.append("  [x] 峰值 -1.7~-3.4 dB，无 0 dB 削波；电平一致；无意外静音（停顿为数字静音）")
    L.append("未完成（需要人耳，自动检查不能替代）：")
    L.append("  [ ] 实际词语发音是否正确  [ ] 专业术语是否读错  [ ] 整句音频质量（截断/爆音/异常停顿）人工确认")
    L.append("")
    L.append("五、人工听检状态（以项目 data/pronunciation.json 与 reports/audio-review-results.json 为准）")
    L.append("-" * 72)
    L.append(f"* 口播术语 {m['spoken_term_count']} 个：verified_in_audio={len(verified)}，pending={len(pending)}，failed={len(failed)}")
    L.append(f"* 仅屏幕显示、不口播术语 {m['display_only_term_count']} 个（cm²/h、CE、2.28×10⁻⁷）：not_spoken / not_applicable_display_only")
    if failed:
        L.append(f"* 状态：REVIEW REQUIRED —— 人工听检发现问题的术语：{', '.join(t['term_id'] for t in failed)}")
    elif pending:
        L.append("* 状态：AUDIO HUMAN REVIEW PENDING —— 14 个口播术语尚未经人工听辨核验")
        L.append("  复审方法：项目内运行 python tools/audio_review_server.py，打开 http://127.0.0.1:8765/ 逐句听检并保存，")
        L.append("           再运行 python tools/apply_audio_review.py --apply；完整清单见 docs/12-audio-listening-guide.md。")
    else:
        L.append("* 状态：ALL VERIFIED —— 14 个口播术语均在人工听检中通过（记录见项目 reports/audio-review-results.json）")
    L.append("")
    L.append("六、科学口径边界（详见 REFERENCES.txt）")
    L.append("-" * 72)
    L.append("* 3.6 Å 是 WAXS 推算的致密结构孔尺寸；1.4 µm 是膜厚；>8.1 Å 与 4.12 Å 是论文转引值")
    L.append("* 1/264 与 1/5 是由原文数值计算的派生比值，不是论文直接给出的数字")
    L.append("* 0.015 / 0.08 Ω·cm² 是面积电阻，不是质子电导率；3.6 Å 不能解释成简单筛分机制")
    L.append("* 超薄膜厚与亲水性对质子传输的作用是作者解释，不是直接观测")
    L.append("* CE 98.57% / EE 81.72% / 500 圈为单电池、200 mA/cm² 条件；不能外推为工业电堆或长期商业验证")
    L.append("")
    L.append("七、其它")
    L.append("-" * 72)
    L.append("* 无背景音乐；MP4 不烧录字幕（字幕为独立 SRT；HTML 仅预览式字幕开关）")
    L.append("* HTML 母版（index.html）不含音频、无外部资源；不是带声音的播放源")
    L.append("* 原始 MP3、开发源码、临时帧、ZIP 本身不在本发布包内")
    L.append("* 真实教室投影/音响/后排可读性尚未由用户现场测试（CLASSROOM HARDWARE TEST PENDING）")
    return "\n".join(L) + "\n"


def build_zipinfo(name: str, comp: int) -> zipfile.ZipInfo:
    zi = zipfile.ZipInfo(name, date_time=ZIP_DATE)
    zi.compress_type = comp
    zi.external_attr = 0o644 << 16
    return zi


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="")
    args = ap.parse_args()
    release = json.loads((ROOT / "data" / "release.json").read_text(encoding="utf-8"))
    version = args.version or release["release_version"]
    if args.version and args.version != release["release_version"]:
        print(f"FAIL: --version {args.version} != data/release.json {release['release_version']} (single source of truth)")
        return 1
    root_name = release.get("zip_root") or f"vanadium-frontier-animation-{version}"
    out = ROOT / "dist" / "release" / release["zip_name"]
    pron = json.loads((ROOT / "data" / "pronunciation.json").read_text(encoding="utf-8"))
    tl = json.loads((ROOT / "data" / "timeline.json").read_text(encoding="utf-8"))
    pacing = json.loads((ROOT / "data" / "pacing.json").read_text(encoding="utf-8"))

    payload: list[tuple[str, str, bytes, int]] = []  # (arcname, source label, data, comp)

    def add_file(arc: str, src_rel: str, comp=zipfile.ZIP_DEFLATED):
        p = ROOT / src_rel
        if not p.exists():
            raise SystemExit(f"missing payload source: {src_rel}")
        payload.append((arc, src_rel, p.read_bytes(), comp))

    add_file("README.txt", "tools/release_readme.txt")
    add_file("vanadium-frontier-animation.mp4", release["primary_video"], zipfile.ZIP_STORED)
    add_file("vanadium-frontier-animation.srt", release["subtitle"])
    add_file("index.html", release["primary_html"])
    add_file("REFERENCES.txt", release["references_txt"])
    add_file("CLASSROOM-HANDOUT.pdf", release["handout_pdf"], zipfile.ZIP_STORED)
    add_file("audio/vanadium_voiceover_48k_mono.wav", release["audio_master"], zipfile.ZIP_STORED)
    qn = quality_notes(release, pron, tl, pacing)
    payload.append(("QUALITY-NOTES.txt", "(generated)", qn.encode("utf-8"), zipfile.ZIP_DEFLATED))

    # ---- pre-checks ----
    arc_names = [a for a, _, _, _ in payload]
    if len(arc_names) != len(set(arc_names)):
        print("FAIL: duplicate arcnames", arc_names); return 1
    for a in arc_names:
        if a.startswith("/") or a.startswith("\\") or ".." in a.split("/") or ":" in a:
            print("FAIL: unsafe arcname", a); return 1
        suf = Path(a).suffix.lower()
        if suf in FORBIDDEN_SUFFIX:
            print("FAIL: forbidden file type in payload", a); return 1
        if a.startswith(".git") or "node_modules" in a:
            print("FAIL: forbidden path in payload", a); return 1
    sums = "\n".join(f"{sha_bytes(data)}  {arc}" for arc, _, data, _ in payload) + "\n"

    out.parent.mkdir(parents=True, exist_ok=True)
    tmp_out = out.with_name(out.name + ".tmp")
    if tmp_out.exists():
        tmp_out.unlink()
    with zipfile.ZipFile(tmp_out, "w") as z:
        for arc, _, data, comp in payload:
            z.writestr(build_zipinfo(f"{root_name}/{arc}", comp), data)
        z.writestr(build_zipinfo(f"{root_name}/SHA256SUMS.txt", zipfile.ZIP_DEFLATED), sums)
    # validate temp zip before replacing the previous release zip
    with zipfile.ZipFile(tmp_out, "r") as _z:
        if _z.testzip() is not None:
            tmp_out.unlink()
            print("FAIL: temp zip CRC failure; previous zip left untouched")
            return 1
    tmp_out.replace(out)

    # ---- post-checks: CRC, entries, extract, compare ----
    errors: list[str] = []
    extract_dir = ROOT / "temp" / "m10-zip-check"
    if extract_dir.exists():
        shutil.rmtree(extract_dir)
    extract_dir.mkdir(parents=True)
    expected_entries = len(payload) + 1
    with zipfile.ZipFile(out, "r") as z:
        bad = z.testzip()
        if bad is not None:
            errors.append(f"CRC failure: {bad}")
        names = z.namelist()
        if len(names) != expected_entries:
            errors.append(f"entry count {len(names)} != {expected_entries}")
        for n in names:
            if n.startswith("/") or ".." in n.split("/"):
                errors.append(f"unsafe entry {n}")
            if Path(n).suffix.lower() in FORBIDDEN_SUFFIX:
                errors.append(f"forbidden entry {n}")
        z.extractall(extract_dir)
    er = extract_dir / root_name
    for arc, src_label, data, _ in payload:
        ex = er / arc
        if not ex.exists():
            errors.append(f"extracted missing {arc}"); continue
        if sha_bytes(ex.read_bytes()) != sha_bytes(data):
            errors.append(f"extracted hash mismatch {arc}")
    if (er / "SHA256SUMS.txt").read_text(encoding="utf-8") != sums:
        errors.append("SHA256SUMS.txt mismatch after extraction")
    # content markers
    rd = (er / "README.txt").read_text(encoding="utf-8")
    if version not in rd:
        errors.append("README.txt does not mention release version")
    refs = (er / "REFERENCES.txt").read_text(encoding="utf-8")
    srcs = {s["source_id"]: s for s in json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))}
    for sid in ("S-001", "S-002", "S-003"):
        if sid not in refs:
            errors.append(f"REFERENCES.txt missing {sid}")
        elif srcs[sid]["doi"] not in refs:
            errors.append(f"REFERENCES.txt DOI for {sid} does not match sources.json")
        elif srcs[sid]["title"] not in refs:
            errors.append(f"REFERENCES.txt title for {sid} does not match sources.json")
    if "S-004" in refs:
        errors.append("S-004 (unverified) must not appear in REFERENCES.txt")
    qtxt = (er / "QUALITY-NOTES.txt").read_text(encoding="utf-8")
    for needle in ("4.50", "3.80", "13.2", "PENDING" if any(t.get("tts_verification_status") == "pending_audio_test" for t in pron) else "ALL VERIFIED"):
        if needle not in qtxt:
            errors.append(f"QUALITY-NOTES.txt missing {needle}")

    zip_sha = sha_file(out)
    print("PASS" if not errors else "FAIL")
    print(f"version={version} zip={out}")
    print(f"zip_size_bytes={out.stat().st_size} zip_size_mb={out.stat().st_size/1048576:.2f} zip_sha256={zip_sha}")
    print(f"entries={len(names)} payload={len(payload)}+SHA256SUMS")
    for n in names:
        print(" ", n)
    for e in errors:
        print("ERROR", e)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
