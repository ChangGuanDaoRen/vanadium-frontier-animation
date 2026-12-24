#!/usr/bin/env python3
"""Integration tests for tools/audio_review_server.py (M11.2 security + partial save + concurrency).

Starts the real local server on 127.0.0.1 with an ephemeral port and a TEMP results path
(tempfile.TemporaryDirectory); the real reports/audio-review-results.json is never touched.
Run: python -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import socket
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import audio_review_server as srv  # noqa: E402
import audio_review_lib as lib     # noqa: E402

NOW = "2026-12-24T12:00:00+08:00"


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def partial_payload(manifest, confirmed=False):
    """A valid partial payload: only L01 judged (pass), everything else pending."""
    l01 = manifest["lines"][0]
    lines = []
    terms = []
    for i, l in enumerate(manifest["lines"]):
        if l["line_id"] == "L01":
            checks = [{"term_id": t["term_id"], "verdict": "pass", "notes": "", "checked_at": NOW} for t in l["term_occurrences"]]
            lines.append({"line_id": l["line_id"], "audio_file": l["audio_file"], "sha256": l["sha256"],
                          "played_to_end": True, "human_confirmed": True, "verdict": "pass", "notes": "",
                          "checked_at": NOW, "term_checks": checks})
        else:
            checks = [{"term_id": t["term_id"], "verdict": "pending", "notes": "", "checked_at": None} for t in l["term_occurrences"]]
            lines.append({"line_id": l["line_id"], "audio_file": l["audio_file"], "sha256": l["sha256"],
                          "played_to_end": False, "human_confirmed": False, "verdict": "pending", "notes": "",
                          "checked_at": None, "term_checks": checks})
    for t in manifest["terms"]:
        occs = []
        for o in t["occurrences"]:
            v = "pass" if o["line_id"] == "L01" else "pending"
            occs.append({"line_id": o["line_id"], "phrase": o["phrase"],
                         "sha256": next(l["sha256"] for l in manifest["lines"] if l["line_id"] == o["line_id"]),
                         "verdict": v, "notes": "", "checked_at": NOW if v != "pending" else None})
        terms.append({"term_id": t["term_id"], "occurrences": occs})
    return {"schema_version": "1.0", "script_version": manifest["script_version"], "reviewed_at": NOW,
            "reviewer": "", "confirmed_human_listened": confirmed, "lines": lines, "terms": terms}


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.results = Path(cls.tmp.name) / "audio-review-results.json"
        cls.port = free_port()
        cls.manifest_path = ROOT / "data" / "audio-review-manifest.json"
        cls.manifest = lib.load_json(cls.manifest_path)
        cls.httpd, cls.token = srv.serve(cls.port, cls.results, cls.manifest_path)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        time.sleep(0.2)
        cls.base = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.tmp.cleanup()

    def setUp(self):
        if self.results.exists():
            self.results.unlink()

    def req(self, method="GET", path="/", headers=None, body=None, host=None, raw_headers=False):
        url = self.base + path
        h = {"Host": host or f"127.0.0.1:{self.port}"}
        if headers:
            h.update(headers)
        data = body
        if isinstance(body, (dict, list)) and not raw_headers:
            data = json.dumps(body).encode("utf-8")
            h.setdefault("Content-Type", "application/json")
        req = urllib.request.Request(url, data=data, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def post_headers(self):
        return {"Origin": self.base, "X-CSRF-Token": self.token, "Content-Type": "application/json"}

    def test_index_injects_csrf_token(self):
        code, body = self.req()
        self.assertEqual(code, 200)
        self.assertIn(self.token.encode(), body)
        self.assertNotIn(b"__CSRF_TOKEN__", body)

    def test_state_endpoint(self):
        code, body = self.req(path="/api/state")
        self.assertEqual(code, 200)
        j = json.loads(body)
        self.assertEqual(len(j["manifest"]["lines"]), 13)
        self.assertEqual(len(j["current_hashes"]), 13)

    def test_audio_whitelist_and_traversal(self):
        code, _ = self.req(path="/audio/L01_48k.wav")
        self.assertEqual(code, 200)
        self.assertEqual(self.req(path="/audio/L99_48k.wav")[0], 404)
        self.assertEqual(self.req(path="/audio/../data/script.json")[0], 404)
        self.assertEqual(self.req(path="/data/script.json")[0], 404)
        self.assertEqual(self.req(path="/reports/audio-review-results.json")[0], 404)

    def test_options_rejected(self):
        code, _ = self.req(method="OPTIONS", path="/api/results")
        self.assertEqual(code, 405)

    def test_valid_partial_save(self):
        code, body = self.req(method="POST", path="/api/results", headers=self.post_headers(), body=partial_payload(self.manifest))
        self.assertEqual(code, 200, body)
        j = json.loads(body)
        self.assertTrue(j["ok"])
        self.assertEqual(j["state"], "PENDING")
        self.assertTrue(self.results.exists())
        saved = json.loads(self.results.read_text(encoding="utf-8"))
        self.assertFalse(saved["confirmed_human_listened"])
        self.assertEqual(len(saved["lines"]), 13)

    def test_bad_origin_rejected(self):
        h = self.post_headers(); h["Origin"] = "http://evil.example"
        self.assertEqual(self.req(method="POST", path="/api/results", headers=h, body=partial_payload(self.manifest))[0], 403)
        h2 = self.post_headers(); del h2["Origin"]
        self.assertEqual(self.req(method="POST", path="/api/results", headers=h2, body=partial_payload(self.manifest))[0], 403)
        h3 = self.post_headers(); h3["Origin"] = "null"
        self.assertEqual(self.req(method="POST", path="/api/results", headers=h3, body=partial_payload(self.manifest))[0], 403)

    def test_bad_host_rejected(self):
        h = self.post_headers()
        code, _ = self.req(method="POST", path="/api/results", headers=h, body=partial_payload(self.manifest), host="evil.example")
        self.assertEqual(code, 403)
        self.assertEqual(self.req(path="/", host="evil.example")[0], 403)

    def test_missing_or_wrong_csrf_rejected(self):
        h = self.post_headers(); del h["X-CSRF-Token"]
        self.assertEqual(self.req(method="POST", path="/api/results", headers=h, body=partial_payload(self.manifest))[0], 403)
        h2 = self.post_headers(); h2["X-CSRF-Token"] = "deadbeef"
        self.assertEqual(self.req(method="POST", path="/api/results", headers=h2, body=partial_payload(self.manifest))[0], 403)

    def test_content_type_enforced(self):
        h = self.post_headers(); h["Content-Type"] = "text/plain"
        code, _ = self.req(method="POST", path="/api/results", headers=h,
                           body=json.dumps(partial_payload(self.manifest)).encode("utf-8"), raw_headers=True)
        self.assertEqual(code, 415)

    def test_invalid_json_rejected(self):
        h = self.post_headers()
        code, _ = self.req(method="POST", path="/api/results", headers=h, body=b"{not json", raw_headers=True)
        self.assertEqual(code, 400)

    def test_oversized_rejected(self):
        h = self.post_headers()
        h["Content-Length"] = str(5 * 1024 * 1024)
        code, _ = self.req(method="POST", path="/api/results", headers=h, body=b"{}", raw_headers=True)
        self.assertEqual(code, 413)

    def test_stale_audio_returns_409(self):
        p = partial_payload(self.manifest)
        p["lines"][0]["sha256"] = "0" * 64
        code, body = self.req(method="POST", path="/api/results", headers=self.post_headers(), body=p)
        self.assertEqual(code, 409, body)
        self.assertEqual(json.loads(body)["code"], "stale_audio")
        self.assertFalse(self.results.exists())

    def test_invalid_payload_rejected(self):
        p = partial_payload(self.manifest)
        p["lines"][0]["verdict"] = "pass"
        p["lines"][0]["human_confirmed"] = False  # non-pending without human confirmation
        code, body = self.req(method="POST", path="/api/results", headers=self.post_headers(), body=p)
        self.assertEqual(code, 400, body)
        self.assertFalse(self.results.exists())

    def test_concurrent_saves_leave_valid_json(self):
        errs = []
        def worker(i):
            p = partial_payload(self.manifest)
            p["reviewer"] = f"w{i}"
            code, body = self.req(method="POST", path="/api/results", headers=self.post_headers(), body=p)
            if code != 200:
                errs.append((i, code, body[:80]))
        threads = [threading.Thread(target=worker, args=(i,)) for i in range(8)]
        for t in threads: t.start()
        for t in threads: t.join()
        self.assertEqual(errs, [])
        saved = json.loads(self.results.read_text(encoding="utf-8"))
        self.assertEqual(saved["schema_version"], "1.0")
        self.assertEqual(len(saved["lines"]), 13)
        self.assertTrue(saved["reviewer"].startswith("w"))
        # no temp files left behind
        leftovers = [p.name for p in self.results.parent.iterdir() if p.name.startswith(self.results.name) and p.name != self.results.name]
        self.assertEqual(leftovers, [])


if __name__ == "__main__":
    unittest.main()
