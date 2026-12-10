from __future__ import annotations

import os
import shutil
import sys
from typing import Iterable


def _supports_color() -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


class Palette:
    def __init__(self, enabled: bool | None = None) -> None:
        self.enabled = _supports_color() if enabled is None else enabled

    def _wrap(self, code: str, text: str) -> str:
        if not self.enabled:
            return text
        return f"\033[{code}m{text}\033[0m"

    def bold(self, text: str) -> str:
        return self._wrap("1", text)

    def dim(self, text: str) -> str:
        return self._wrap("2", text)

    def accent(self, text: str) -> str:
        return self._wrap("36", text)

    def subtle(self, text: str) -> str:
        return self._wrap("90", text)


class CleanConsole:
    """Minimal, static ChatGPT-inspired terminal renderer without bounce or spinners."""

    def __init__(self, width: int | None = None, color: bool | None = None) -> None:
        term_width = shutil.get_terminal_size((84, 24)).columns
        self.width = max(56, min(width or term_width, 96))
        self.palette = Palette(enabled=color)

    def rule(self) -> str:
        return self.palette.subtle("─" * self.width)

    def header(self, title: str = "DEVCHAT", subtitle: str = "") -> str:
        left = self.palette.bold(title)
        right = self.palette.dim(subtitle) if subtitle else ""
        top = f"  {left}  {right}".rstrip() if right else f"  {left}"
        return f"\n{top}\n  {self.palette.subtle('─' * (self.width - 4))}\n"

    def prompt_label(self) -> str:
        return f"\n{self.palette.bold('You')} {self.palette.accent('›')} "

    def reply(self, body: str, tag: str | None = None) -> str:
        label = self.palette.bold("DEVCHAT")
        meta = f"  {self.palette.dim(f'[{tag}]')}" if tag else ""
        lines = [line.rstrip() for line in body.strip().splitlines()]
        formatted = "\n".join(f"  {line}" if line else "" for line in lines)
        return f"\n{label}{meta}\n{formatted}\n"

    def note(self, text: str) -> str:
        return f"  {self.palette.dim(text)}"

    def command_list(self, items: Iterable[tuple[str, str]]) -> str:
        rows = [f"  {self.palette.accent(cmd.ljust(14))} {desc}" for cmd, desc in items]
        return "\n".join(rows)
