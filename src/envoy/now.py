"""The pack for a nexus: its chairs' status, the agenda under it, and its mail."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

from envoy.agenda_store import arrange, open_rows, under
from envoy.mapfile import open_chair
from envoy.notes_store import note_list
from envoy.status_store import compose


def now_view(root: Path, home: Path, chair: str, *, today: date | None = None) -> dict[str, Any]:
    caller = open_chair(root, chair, home)
    if caller is None:
        return {"ok": False, "error": "unknown_chair"}
    if not caller.is_nexus:
        return {"ok": False, "error": "nexus_only"}
    day = today or date.today()
    rows = under(root, home, caller, open_rows(root, home))
    mail = note_list(root, home, chair=chair)
    return {
        "ok": True,
        "today": day.isoformat(),
        "forefronts": compose(root, home, caller),
        "agenda": arrange(rows, day),
        "mail": mail.get("notes") or [],
    }
