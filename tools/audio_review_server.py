#!/usr/bin/env python3
"""audio_review_server.py — local-only listening review workbench server (M10).

Security / scope:
  - binds 127.0.0.1 only (never a public interface); default port 8765
  - serves exactly three kinds of GET: / (tools/audio-review.html), /api/state, /audio/<LXX_48k.wav>
    where the WAV names are whitelisted from data/audio-review-manifest.json (no directory listing,
    no path traversal, no arbitrary project files)
  - accepts POST only to /api/results; the server always writes to its own fixed results path
    (default reports/audio-review-results.json), never to a client-supplied path
  - standard library only

Usage:
  python tools/audio_review_server.py [--port 8765] [--results reports/audio-review-results.json]
  then open http://127.0.0.1:8765/ in Chrome/Edge.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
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


def make_handler(manifest_path: Path, results_path: Path):
    state = {"manifest": None, "mtime": None}

    def manifest() -> dict:
        m = manifest_path.stat().st_mtime
        if state["manifest"] is None or state["mtime"] != m:
            state["manifest"] = lib.load_json(manifest_path)
            state["mtime"] = m
        return state["manifest"]

    class Handler(BaseHTTPRequestHandler):
        server_version = "AudioReview/1.0"

        def log_message(self, fmt, *args):  # keep console quiet except errors
            pass

        def _send(self, code: int, body: bytes, ctype: str, extra: dict | None = None):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def _json(self, code: int, obj):
            self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def do_GET(self):
            path = urlsplit(self.path).path
            if path in ("/", "/index.html"):
                if not HTML_PATH.exists():
                    return self._json(500, {"error": "workbench html missing"})
                return self._send(200, HTML_PATH.read_bytes(), "text/html; charset=utf-8")
            if path == "/api/state":
                try:
                    man = manifest()
                    cur = lib.line_hashes(man, ROOT)
                    results = lib.load_json(results_path) if results_path.exists() else None
                except Exception as e:  # noqa: BLE001
                    return self._json(500, {"error": str(e)})
                return self._json(200, {"manifest": man, "current_hashes": cur, "results": results, "results_path": str(results_path.relative_to(ROOT)) if results_path.is_relative_to(ROOT) else str(results_path)})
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
            path = urlsplit(self.path).path
            if path != "/api/results":
                return self._json(404, {"error": "not found"})
            length = self.headers.get("Content-Length")
            try:
                n = int(length or "0")
            except ValueError:
                return self._json(400, {"error": "bad content-length"})
            if n <= 0 or n > MAX_BODY:
                return self._json(413, {"error": "payload too large or empty"})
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
                return self._json(400, {"ok": False, "errors": errors[:40], "error_count": len(errors), "summary": summary})
            results_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = results_path.with_suffix(results_path.suffix + ".tmp")
            tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            tmp.replace(results_path)
            rel = str(results_path.relative_to(ROOT)) if results_path.is_relative_to(ROOT) else str(results_path)
            return self._json(200, {"ok": True, "saved_to": rel, "summary": summary})

    return Handler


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
    httpd = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(manifest_path, results_path))
    print(f"audio review workbench: http://127.0.0.1:{args.port}/")
    print(f"  manifest: {manifest_path.relative_to(ROOT) if manifest_path.is_relative_to(ROOT) else manifest_path}")
    print(f"  results : {results_path.relative_to(ROOT) if results_path.is_relative_to(ROOT) else results_path}")
    print("  bind    : 127.0.0.1 only (Ctrl+C to stop)")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
