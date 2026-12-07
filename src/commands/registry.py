"""Command catalog metadata for DEVCHAT sidebar and help views."""
from __future__ import annotations

COMMAND_GROUPS: dict[str, list[str]] = {
    "System & Sync": ["/doctor", "/sys", "/sync", "/pulse", "/date", "/history"],
    "Search & Tools": ["/find", "/calc", "/decode", "/encode", "/subnet", "/hash", "/snippet", "/export"],
    "Workspace & Study": ["/project", "/projects", "/remember", "/memories", "/quiz", "/teach"],
}
