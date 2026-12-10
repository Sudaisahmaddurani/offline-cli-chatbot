from __future__ import annotations

import getpass
import json
import os
import random
from datetime import datetime
from pathlib import Path


def _time_period(now: datetime | None = None) -> tuple[str, str]:
    hour = (now or datetime.now()).hour
    if 5 <= hour < 12:
        return "morning", "Good morning"
    if 12 <= hour < 17:
        return "afternoon", "Good afternoon"
    if 17 <= hour < 21:
        return "evening", "Good evening"
    return "late_night", "Working late"


def _vault_stats(data_dir: Path) -> tuple[int, int]:
    if not data_dir.exists():
        return 0, 0
    json_files = sorted(data_dir.rglob("*.json"))
    total_entries = 0
    for jf in json_files:
        try:
            payload = json.loads(jf.read_text(encoding="utf-8"))
            if isinstance(payload, list):
                total_entries += len(payload)
            elif isinstance(payload, dict) and isinstance(payload.get("entries"), list):
                total_entries += len(payload["entries"])
        except Exception:
            continue
    return len(json_files), total_entries


def build_greeting(repo_root: Path | None = None, now: datetime | None = None) -> str:
    root = repo_root or Path(__file__).resolve().parent.parent
    current = now or datetime.now()
    period, salutation = _time_period(current)
    packs, entries = _vault_stats(root / "data")

    try:
        user = getpass.getuser()
    except Exception:
        user = os.environ.get("USER", "operator")

    host = os.uname().nodename if hasattr(os, "uname") else "local"
    stamp = current.strftime("%a %b %d · %H:%M")

    openers = {
        "morning": [
            f"{salutation}, {user}. Fresh start on {stamp}.",
            f"{salutation}, {user} — coffee or tea, the offline bench is ready ({stamp}).",
        ],
        "afternoon": [
            f"{salutation}, {user}. Session live on {stamp}.",
            f"{salutation}, {user} — steady afternoon run on {stamp}.",
        ],
        "evening": [
            f"{salutation}, {user}. Evening lab window open ({stamp}).",
            f"{salutation}, {user} — quiet evening session started ({stamp}).",
        ],
        "late_night": [
            f"{salutation}, {user} — quiet hours on {stamp}. Keep your pace steady.",
            f"{salutation}, {user}. Late session active on {stamp} — no rush, just clean work.",
        ],
    }

    line_1 = random.choice(openers[period])
    line_2 = f"DEVCHAT offline ready on {user}@{host} · {packs} packs / {entries} entries loaded."
    line_3 = "Type /help for commands, /find <topic> to search notes, or ask a question straight up."
    return f"{line_1}\n{line_2}\n{line_3}"
