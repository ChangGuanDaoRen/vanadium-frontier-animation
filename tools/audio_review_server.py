#!/usr/bin/env python3
"""audio_review_server.py (M11) — local-only listening review workbench server.

Security model (localhost-only QA tool):
  - binds 127.0.0.1 only; default port 8765
  - every request must carry Host: 127.0.0.1:<port> (others -> 403)
  - POST /api/results requires:
      Origin: http://127.0.0.1:<port>     (missing / null / other -> 403)
      X-CSRF-Token: <per-process random token>  (mismatch/missing -> 403)
      Content-Type: application/json      (others -> 415)
      body <= 4 MB                        (too large -> 413)
  - GET whitelist only: / (workbench html, CSRF token injected into <meta>),
    /api/state, /audio/<LXX_48k.wav> (names from manifest, Range supported)
  - no directory listing, no arbitrary files, no CORS headers, OPTIONS -> 405
  - results path is fixed by the server (CLI --results, default reports/audio-review-results.json);
    writes are serialized with a lock + unique temp file + fsync + atomic os.replace
  - stale audio (payload sha256 != current WAV) -> 409 {"code":"stale_audio"}
  - standard library only

Usage: python tools/audio_review_server.py [--port 8765] [--results reports/audio-review-results.json]
       then open http://127.0.0.1:8765/
"""
from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import sys
import threading
import uuid
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_review_lib as lib  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HTML_PATH = ROOT / "tools" / "audio-review.html"
DEFAULT_MANIFEST = ROOT / "data" / "audio-review-manifest.json"
DEFAULT_RESULTS = ROOT / "reports" / "audio-review-results.json"
MAX_BODY = 4 * 1024 * 1024
WAV_RE = re.compile(r"^/audio/(L\d\d_48k\.wav)$")


def make_handler(manifest_path: Path, results_path: Path, port: int, token: str):
    state = {"manifest": None, "mtime": None}
    write_lock = threading.Lock()
    host = f"127.0.0.1:{port}"
    origin = f"http://127.0.0.1:{port}"

    def manifest() -> dict:
        m = manifest_path.stat().st_mtime
        if state["manifest"] is None or state["mtime"] != m:
            state["manifest"] = lib.load_json(manifest_path)
            state["mtime"] = m
        return state["manifest"]

    class Handler(BaseHTTPRequestHandler):
        server_version = "AudioReview/2.0"

        def log_message(self, fmt, *args):
            pass

        def _send(self, code: int, body: bytes, ctype: str, extra: dict | None = None):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def _json(self, code: int, obj):
            self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def _host_ok(self) -> bool:
            return (self.headers.get("Host") or "").strip() == host

        def do_OPTIONS(self):
            self._json(405, {"error": "method not allowed"})

        def do_GET(self):
            if not self._host_ok():
                return self._json(403, {"error": "bad Host header"})
            path = urlsplit(self.path).path
            if path in ("/", "/index.html"):
                if not HTML_PATH.exists():
                    return self._json(500, {"error": "workbench html missing"})
                html = HTML_PATH.read_text(encoding="utf-8").replace("__CSRF_TOKEN__", token)
                return self._send(200, html.encode("utf-8"), "text/html; charset=utf-8")
            if path == "/api/state":
                try:
                    man = manifest()
                    cur = lib.line_hashes(man, ROOT)
                    results = lib.load_json(results_path) if results_path.exists() else None
                except Exception as e:  # noqa: BLE001
                    return self._json(500, {"error": str(e)})
                rel = str(results_path.relative_to(ROOT)) if results_path.is_relative_to(ROOT) else str(results_path)
                stale = any(cur.get(l["line_id"]) != l["sha256"] for l in man["lines"])
                if stale:
                    state = "STALE_AUDIO"
                elif results is None:
                    state = "DRAFT"
                else:
                    rerrs, rsum = lib.validate_results(results, man, current_hashes=cur, require_complete=False)
                    if rerrs:
                        state = "STALE_AUDIO" if any("sha256" in e for e in rerrs) else "DRAFT"
                    else:
                        state = lib.overall_state(rsum)
                return self._json(200, {"manifest": man, "current_hashes": cur, "results": results,
                                        "results_path": rel, "state": state})
            m = WAV_RE.match(path)
            if m:
                try:
                    man = manifest()
                except Exception as e:  # noqa: BLE001
                    return self._json(500, {"error": str(e)})
                allowed = {Path(l["audio_file"]).name for l in man["lines"]}
                name = m.group(1)
                if name not in allowed:
                    return self._json(404, {"error": "unknown audio"})
                wav = ROOT / "dist" / "audio" / "lines" / name
                if not wav.exists():
                    return self._json(404, {"error": "audio file missing"})
                data = wav.read_bytes()
                rng = self.headers.get("Range")
                if rng:
                    mm = re.match(r"^bytes=(\d*)-(\d*)$", rng.strip())
                    if mm:
                        start = int(mm.group(1)) if mm.group(1) else 0
                        end = int(mm.group(2)) if mm.group(2) else len(data) - 1
                        end = min(end, len(data) - 1)
                        if start > end or start >= len(data):
                            return self._send(416, b"", "audio/wav", {"Content-Range": f"bytes */{len(data)}"})
                        chunk = data[start:end + 1]
                        return self._send(206, chunk, "audio/wav", {
                            "Accept-Ranges": "bytes",
                            "Content-Range": f"bytes {start}-{end}/{len(data)}",
                        })
                return self._send(200, data, "audio/wav", {"Accept-Ranges": "bytes"})
            return self._json(404, {"error": "not found"})

        def do_POST(self):
            if not self._host_ok():
                return self._json(403, {"error": "bad Host header"})
            path = urlsplit(self.path).path
            if path != "/api/results":
                return self._json(404, {"error": "not found"})
            if (self.headers.get("Origin") or "") != origin:
                return self._json(403, {"error": "bad or missing Origin"})
            if (self.headers.get("X-CSRF-Token") or "") != token:
                return self._json(403, {"error": "bad or missing CSRF token"})
            ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            if ctype != "application/json":
                return self._json(415, {"error": "Content-Type must be application/json"})
            try:
                n = int(self.headers.get("Content-Length") or "0")
            except ValueError:
                return self._json(400, {"error": "bad content-length"})
            if n <= 0:
                return self._json(400, {"error": "empty body"})
            if n > MAX_BODY:
                return self._json(413, {"error": "payload too large"})
            try:
                payload = json.loads(self.rfile.read(n).decode("utf-8"))
            except Exception:  # noqa: BLE001
                return self._json(400, {"error": "invalid JSON"})
            try:
                man = manifest()
                cur = lib.line_hashes(man, ROOT)
            except Exception as e:  # noqa: BLE001
                return self._json(500, {"error": str(e)})
            errors, summary = lib.validate_results(payload, man, current_hashes=cur, require_complete=False)
            if errors:
                stale = any("sha256" in e for e in errors)
                return self._json(409 if stale else 400, {
                    "ok": False, "code": "stale_audio" if stale else "invalid_results",
                    "errors": errors[:40], "error_count": len(errors), "summary": summary,
                })
            results_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = results_path.with_name(f"{results_path.name}.{os.getpid()}.{uuid.uuid4().hex}.tmp")
            with write_lock:
                try:
                    with open(tmp, "w", encoding="utf-8") as f:
                        f.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
                        f.flush()
                        os.fsync(f.fileno())
                    os.replace(tmp, results_path)
                except Exception as e:  # noqa: BLE001
                    try:
                        if tmp.exists():
                            tmp.unlink()
                    except OSError:
                        pass
                    return self._json(500, {"error": f"write failed: {e}"})
            rel = str(results_path.relative_to(ROOT)) if results_path.is_relative_to(ROOT) else str(results_path)
            return self._json(200, {"ok": True, "saved_to": rel, "summary": summary, "state": lib.overall_state(summary)})

    return Handler


def serve(port: int, results: Path, manifest: Path):
    token = secrets.token_hex(24)
    httpd = ThreadingHTTPServer(("127.0.0.1", port), make_handler(manifest, results, port, token))
    return httpd, token


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--results", default=str(DEFAULT_RESULTS))
    ap.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    args = ap.parse_args()
    results_path = Path(args.results)
    if not results_path.is_absolute():
        results_path = ROOT / results_path
    manifest_path = Path(args.manifest)
    if not manifest_path.is_absolute():
        manifest_path = ROOT / manifest_path
    if not manifest_path.exists():
        print(f"manifest missing: {manifest_path} (run: python tools/build_review_manifest.py)")
        return 1
    httpd, _token = serve(args.port, results_path, manifest_path)
    shown = results_path.relative_to(ROOT) if results_path.is_relative_to(ROOT) else results_path
    print(f"audio review workbench: http://127.0.0.1:{args.port}/")
    print(f"  manifest: {manifest_path}")
    print(f"  results : {shown}")
    print("  bind    : 127.0.0.1 only; Origin/Host/CSRF/Content-Type enforced (Ctrl+C to stop)")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
