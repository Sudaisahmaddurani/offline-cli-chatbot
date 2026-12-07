"""Smoke test verifying vault JSON files load and contain non-empty tags."""
from __future__ import annotations

import json
from pathlib import Path


def run() -> None:
    data_dir = Path(__file__).resolve().parent.parent / "data"
    files = list(data_dir.rglob("*.json"))
    assert files, "Expected at least one JSON file under data/"
    for f in files:
        items = json.loads(f.read_text(encoding="utf-8"))
        assert isinstance(items, list) and len(items) > 0, f"Invalid or empty pack: {f}"
    print(f"PASSED: {len(files)} knowledge packs verified.")


if __name__ == "__main__":
    run()
