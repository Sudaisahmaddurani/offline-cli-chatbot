"""Shared text and formatting helpers for DEVCHAT modules."""
from __future__ import annotations


def slugify_name(raw: str, fallback: str = "general") -> str:
    cleaned = "".join(ch.lower() if ch.isalnum() or ch in ("-", "_") else "-" for ch in raw.strip())
    slug = cleaned.strip("-")
    return slug or fallback


def preview_line(text: str, limit: int = 90) -> str:
    compact = " ".join(text.split())
    if len(compact) <= limit:
        return compact
    return compact[: limit - 3].rstrip() + "..."
