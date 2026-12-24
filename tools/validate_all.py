#!/usr/bin/env python3
"""validate_all.py — run every checker for the delivery and print one table.

Runs (with real exit codes):
  python tools/check_evidence.py
  python tools/check_script.py
  python tools/check_audio.py
  python tools/check_timeline.py
  python tools/check_storyboard.py
  python tools/check_final_assets.py
  node tools/asset-live-check.mjs index.html
  node <javascript-animation skill>/layout-check.mjs index.html --every 0.1   (if the skill exists)
  node <javascript-animation skill>/asset-audit.mjs index.html               (static hit count; live check on
                                                                              Windows file:// mis-flags the page itself)

Exit 0 only if every blocking check passed.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = Path(r"C:\Users\ChangGuanDaoRen\.pi\agent\skills\javascript-animation\scripts")


def run(cmd: list[str]) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    out = (p.stdout or "") + (p.stderr or "")
    return p.returncode, out.strip()


def main() -> int:
    rows = []
    ok_all = True

    py_checks = ["check_evidence", "check_script", "check_audio", "check_timeline", "check_storyboard", "check_final_assets"]
    for name in py_checks:
        code, out = run([sys.executable, f"tools/{name}.py"])
        head = out.splitlines()[0] if out else ""
        status = "PASS" if code == 0 else "FAIL"
        ok_all = ok_all and code == 0
        rows.append((f"python tools/{name}.py", code, status, head))
        if code != 0:
            print(f"\n--- {name} output ---\n{out}\n")

    code, out = run(["node", "tools/asset-live-check.mjs", "index.html"])
    status = "PASS" if code == 0 else "FAIL"
    ok_all = ok_all and code == 0
    head = out.splitlines()[-1] if out else ""
    rows.append(("node tools/asset-live-check.mjs index.html", code, status, head))
    if code != 0:
        print(f"\n--- asset-live-check output ---\n{out}\n")

    layout = SKILL / "layout-check.mjs"
    if layout.exists():
        code, out = run(["node", str(layout), "index.html", "--every", "0.1"])
        status = "PASS" if code == 0 else "FAIL"
        ok_all = ok_all and code == 0
        head = out.splitlines()[0] if out else ""
        rows.append(("node <skill>/layout-check.mjs index.html --every 0.1", code, status, head))
        if code != 0:
            print(f"\n--- layout-check output ---\n{out}\n")
    else:
        rows.append(("node <skill>/layout-check.mjs", -1, "SKIP", "skill script not found"))

    audit = SKILL / "asset-audit.mjs"
    if audit.exists():
        code, out = run(["node", str(audit), "index.html"])
        m = re.search(r"(\d+) static hit\(s\)", out)
        static_hits = int(m.group(1)) if m else None
        if static_hits == 0:
            rows.append(("node <skill>/asset-audit.mjs index.html (static)", 0, "WARNING",
                         f"0 static hits; live check on Windows file:// mis-flags the page's own request (see docs/11 §9)"))
        else:
            ok_all = False
            rows.append(("node <skill>/asset-audit.mjs index.html (static)", 1, "FAIL", f"static hits={static_hits}"))

    print(f"{'check':62s} {'exit':>5s}  {'status':8s} detail")
    print("-" * 120)
    for cmd, code, status, head in rows:
        print(f"{cmd:62s} {code:5d}  {status:8s} {head[:60]}")

    failed = [r for r in rows if r[2] == "FAIL"]
    warnings = [r for r in rows if r[2] == "WARNING"]
    print()
    print(f"TOTAL checks={len(rows)} fail={len(failed)} warning={len(warnings)}")
    if failed:
        print("BLOCKING FAIL:", ", ".join(r[0] for r in failed))
    if warnings:
        print("WARNING:", "; ".join(f"{r[0]} -> {r[3]}" for r in warnings))
    print("VALIDATION:", "PASS" if ok_all else "FAIL")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
