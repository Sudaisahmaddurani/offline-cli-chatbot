#!/usr/bin/env python3
"""Repository smoke check for DEVCHAT JSON packs and Python syntax."""
from __future__ import annotations

import json
import py_compile
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    bot_file = root / "bot.py"
    if not bot_file.exists():
        print("ERROR: bot.py missing")
        return 1

    py_compile.compile(str(bot_file), doraise=True)
    json_files = sorted((root / "data").rglob("*.json"))
    total_entries = 0
    for jf in json_files:
        payload = json.loads(jf.read_text(encoding="utf-8"))
        if isinstance(payload, list):
            total_entries += len(payload)

    print(f"OK: bot.py compiled | {len(json_files)} JSON files | {total_entries} vault entries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
