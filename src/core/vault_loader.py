"""Helpers for discovering JSON knowledge packs under data/."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def discover_json_packs(data_root: Path) -> list[Path]:
    if not data_root.exists():
        return []
    return sorted(p for p in data_root.rglob("*.json") if p.is_file())


def load_pack_entries(pack_path: Path) -> list[dict[str, Any]]:
    raw = json.loads(pack_path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        return []
    return [item for item in raw if isinstance(item, dict)]
