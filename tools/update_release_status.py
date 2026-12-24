#!/usr/bin/env python3
"""update_release_status.py (M11) — sync data/release.json status fields from derived state.

Default DRY-RUN. Use --apply to write release_status / audio_review_status / warnings.
State is derived from data/pronunciation.json + reports/audio-review-results.json + audio hashes +
timeline/pacing/script (tools/release_state.py), never from previous report strings.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import release_state  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(release_state.main())
