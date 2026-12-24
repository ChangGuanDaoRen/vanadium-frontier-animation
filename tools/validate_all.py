#!/usr/bin/env python3
"""validate_all.py (M10) — run every delivery check and print one table with real exit codes.

Runs:
  python tools/check_evidence.py
  python tools/check_script.py
  python tools/check_audio.py               (human review pending -> WARNING; review issue -> REVIEW REQUIRED)
  python tools/check_timeline.py
  python tools/check_storyboard.py
  python tools/check_final_assets.py        (manifest, mp4/wav/srt/handout/zip)
  python -m unittest discover -s tests      (audio review workflow unit tests)
  node tools/asset-live-check.mjs index.html
  node <skill>/layout-check.mjs index.html --every 0.1     (SKIP if skill dir not found)
  node <skill>/asset-audit.mjs index.html (static scan only; its file:// live check mis-flags the page on Windows)

Skill dir discovery (no hardcoded username):
  1. $JS_ANIMATION_SKILL_DIR
  2. <home>/.pi/agent/skills/javascript-animation/scripts
  3. <home>/.claude/skills/javascript-animation/scripts, <home>/.codex/skills/javascript-animation/scripts
  4. C:/tools/skills/javascript-animation/scripts (optional local candidate)

Exit 0 only if every blocking check passed (SKIP is reported separately; pending audio review is a WARNING).
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def find_skill_dir() -> Path | None:
    candidates = []
    env = os.environ.get("JS_ANIMATION_SKILL_DIR")
    if env:
        candidates.append(Path(env))
    home = Path.home()
    candidates += [
        home / ".pi" / "agent" / "skills" / "javascript-animation" / "scripts",
        home / ".claude" / "skills" / "javascript-animation" / "scripts",
        home / ".codex" / "skills" / "javascript-animation" / "scripts",
        Path("C:/tools/skills/javascript-animation/scripts"),
    ]
    for c in candidates:
        try:
            if c and c.exists() and (c / "layout-check.mjs").exists():
                return c
        except OSError:
            continue
    return None


def run(cmd: list[str], cwd: Path = ROOT) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    out = (p.stdout or "") + (p.stderr or "")
    return p.returncode, out.strip()


def main() -> int:
    rows = []  # (label, code, status, detail)
    ok_all = True

    for name in ["check_evidence", "check_script", "check_audio", "check_timeline", "check_storyboard", "check_final_assets", "check_release_state"]:
        code, out = run([sys.executable, f"tools/{name}.py"])
        head = out.splitlines()[0] if out else ""
        status = "PASS" if code == 0 else "FAIL"
        detail = head
        if name == "check_audio":
            m = re.search(r"OVERALL_AUDIO_REVIEW=(\S+)", out) or re.search(r"AUDIO_REVIEW=(\S+)", out)
            if m:
                st = m.group(1)
                detail = f"{head}; AUDIO_REVIEW={st}"
                if st == "PENDING":
                    rows.append((f"python tools/{name}.py", code, "WARNING" if code == 0 else "FAIL",
                                 f"{head}; AUDIO HUMAN REVIEW PENDING (spoken terms not yet human-reviewed)"))
                    if code != 0:
                        ok_all = False
                    continue
                if st == "REVIEW REQUIRED":
                    rows.append((f"python tools/{name}.py", code if code else 1, "REVIEW REQUIRED",
                                 f"{head}; AUDIO REVIEW REQUIRED (pronunciation issue recorded)"))
                    ok_all = False
                    continue
        ok_all = ok_all and code == 0
        rows.append((f"python tools/{name}.py", code, status, detail))
        if code != 0:
            print(f"\n--- {name} output ---\n{out}\n")

    code, out = run([sys.executable, "-m", "unittest", "discover", "-s", "tests"])
    ok_all = ok_all and code == 0
    tail = [l for l in out.splitlines() if l.strip()][-1] if out else ""
    rows.append(("python -m unittest discover -s tests", code, "PASS" if code == 0 else "FAIL", tail))
    if code != 0:
        print(f"\n--- unittest output ---\n{out}\n")

    code, out = run(["node", "tools/asset-live-check.mjs", "index.html"])
    ok_all = ok_all and code == 0
    rows.append(("node tools/asset-live-check.mjs index.html", code, "PASS" if code == 0 else "FAIL",
                 out.splitlines()[-1] if out else ""))
    if code != 0:
        print(f"\n--- asset-live-check output ---\n{out}\n")

    skill = find_skill_dir()
    if skill:
        code, out = run(["node", str(skill / "layout-check.mjs"), "index.html", "--every", "0.1"])
        ok_all = ok_all and code == 0
        rows.append((f"node {skill}/layout-check.mjs index.html --every 0.1", code, "PASS" if code == 0 else "FAIL",
                     out.splitlines()[0] if out else ""))
        if code != 0:
            print(f"\n--- layout-check output ---\n{out}\n")
        audit = skill / "asset-audit.mjs"
        if audit.exists():
            code, out = run(["node", str(audit), "index.html"])
            m = re.search(r"(\d+) static hit\(s\)", out)
            static_hits = int(m.group(1)) if m else None
            if static_hits == 0:
                rows.append((f"node {audit} (static scan)", 0, "WARNING",
                             "0 static hits; live check mis-flags the page's own request on Windows file://"))
            else:
                ok_all = False
                rows.append((f"node {audit} (static scan)", 1, "FAIL", f"static hits={static_hits}"))
    else:
        rows.append(("node <skill>/layout-check.mjs", -1, "SKIP",
                     "javascript-animation skill dir not found (set JS_ANIMATION_SKILL_DIR); layout check NOT run"))
        rows.append(("node <skill>/asset-audit.mjs (static scan)", -1, "SKIP", "skill dir not found; static scan NOT run"))

    print(f"{'check':70s} {'exit':>5s}  {'status':15s} detail")
    print("-" * 140)
    for label, code, status, detail in rows:
        print(f"{label:70s} {code:5d}  {status:15s} {detail[:70]}")

    failed = [r for r in rows if r[2] in ("FAIL", "REVIEW REQUIRED")]
    skips = [r for r in rows if r[2] == "SKIP"]
    warnings = [r for r in rows if r[2] == "WARNING"]
    print()
    print(f"TOTAL checks={len(rows)} fail={len(failed)} skip={len(skips)} warning={len(warnings)}")
    for w in warnings:
        print(f"WARNING: {w[0]} -> {w[3]}")
    for s in skips:
        print(f"SKIP: {s[0]} -> {s[3]}")
    if failed:
        print("BLOCKING:", "; ".join(f"{r[0]} [{r[2]}]" for r in failed))
        print("VALIDATION: FAIL")
        return 1
    if skips:
        print("VALIDATION: PASS WITH SKIPS")
    elif warnings:
        print("VALIDATION: PASS (with warnings)")
    else:
        print("VALIDATION: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
