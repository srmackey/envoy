"""FastMCP server. Tools are thin wrappers over the shipped functions."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastmcp import FastMCP

from envoy.agenda_store import agenda_close as agenda_close_fn
from envoy.agenda_store import agenda_list as agenda_list_fn
from envoy.agenda_store import agenda_post as agenda_post_fn
from envoy.agenda_store import agenda_reorder as agenda_reorder_fn
from envoy.agenda_store import agenda_update as agenda_update_fn
from envoy.mapfile import map_list as map_list_fn
from envoy.mapfile import map_upsert as map_upsert_fn
from envoy.mapfile import open_chair
from envoy.notes_store import note_ack as note_ack_fn
from envoy.notes_store import note_gate as note_gate_fn
from envoy.notes_store import note_list as note_list_fn
from envoy.notes_store import note_post as note_post_fn
from envoy.notes_store import note_remove as note_remove_fn
from envoy.notes_store import with_mail_notice
from envoy.now import now_view as now_view_fn
from envoy.status_store import status_get as status_get_fn
from envoy.status_store import status_put as status_put_fn
from envoy.status_store import with_status_notice
from envoy.view_server import keep_page_up

INSTRUCTIONS = """\
Envoy is a local bulletin MCP. Files stay the record for the roster and inbox letters. Envoy stores each chair's status, mail notes, and the agenda. A chair's status here is its one record, with no local copy to publish from, unless that chair's own guidance keeps its status here thin. Every call sends chair. When nexus.md is at the bulletin root, chair is an address: the nexus's own name, or nexus/node. Each nexus folder holds that nexus's records in _envoy/. The record name stays the folder basename. chair nexus still names the root nexus. A bare name that matches one node is that node. When nexus.md is absent, chair is nexus or a MAP.md name and records stay in ENVOY_HOME. now_view is a nexus's pack: its chairs' status, the agenda under it, and its open mail. map_list is the roster API. The agenda is one calendar and one task list for the whole install, kept on the root nexus; agenda_list reads it. If Envoy is down, a chair saves its own status as JSON with the status_put fields at status/<record name>.local.json in its nexus's _envoy/ folder; reads show it at once and the next status_put imports it and removes the file. Session briefs live on the chair-memory store, not here.
"""

mcp = FastMCP("Envoy", instructions=INSTRUCTIONS)

# Clients treat an unset hint as destructive and open to the network.
_READ = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}
_WRITE = {
    "readOnlyHint": False,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}
_CREATE = {
    "readOnlyHint": False,
    "destructiveHint": False,
    "idempotentHint": False,
    "openWorldHint": False,
}
_DELETE = {
    "readOnlyHint": False,
    "destructiveHint": True,
    "idempotentHint": True,
    "openWorldHint": False,
}

_root: Path | None = None
_home: Path | None = None


def set_context(root: Path, home: Path) -> None:
    global _root, _home
    _root = Path(root).resolve()
    _home = Path(home).resolve()


def _ctx() -> tuple[Path, Path]:
    if _root is None or _home is None:
        raise RuntimeError("set_context must run before tools")
    return _root, _home


def _result(chair: str, payload: dict[str, Any]) -> dict[str, Any]:
    root, home = _ctx()
    ref = open_chair(root, chair, home)
    if ref is None:
        return with_mail_notice(payload, home, chair)
    return with_status_notice(with_mail_notice(payload, ref.home, ref.address), ref)


@mcp.tool(annotations=_READ)
def map_list(chair: str) -> dict[str, Any]:
    """Read MAP.md. Nexus caller gets project.yaml join."""
    root, _ = _ctx()
    return _result(chair, map_list_fn(root, chair))


@mcp.tool(annotations=_WRITE)
def map_upsert(
    chair: str,
    name: str,
    inbox: bool,
    description: str,
    status: str,
) -> dict[str, Any]:
    """Create or replace one map row and write MAP.md. Nexus only."""
    root, _ = _ctx()
    return _result(
        chair,
        map_upsert_fn(
            root,
            chair,
            {
                "name": name,
                "inbox": inbox,
                "description": description,
                "status": status,
            },
        ),
    )


@mcp.tool(annotations=_WRITE)
def status_put(
    chair: str,
    forefront: str,
    where_i_left_off: list[str],
    next_steps: list[str],
    open_loops: list[str],
    repo: str | None = None,
    node: str | None = None,
    confirmed: bool = False,
) -> dict[str, Any]:
    """Write a chair's status. Overwrites that chair's document. Without node, writes this chair's own. With node, a nexus writes a chair below it on the principal's direction; a sensitive chair needs confirmed true. The target sees status_changed_from_outside until it writes its own."""
    root, home = _ctx()
    return _result(
        chair,
        status_put_fn(
            root,
            home,
            chair,
            forefront,
            where_i_left_off,
            next_steps,
            open_loops,
            repo=repo,
            node=node,
            confirmed=confirmed,
        ),
    )


@mcp.tool(annotations=_READ)
def status_get(chair: str, node: str | None = None) -> dict[str, Any]:
    """Read a status. A chair reads its own. A nexus also reads its direct children."""
    root, home = _ctx()
    return _result(chair, status_get_fn(root, home, chair, node=node))


@mcp.tool(annotations=_CREATE)
def note_post(
    chair: str,
    intended_for: str,
    inbox: str,
    why: str,
) -> dict[str, Any]:
    """Create a mail note. Author is forced to chair."""
    root, home = _ctx()
    return _result(chair, note_post_fn(root, home, chair, intended_for, inbox, why))


@mcp.tool(annotations=_WRITE)
def note_list(chair: str) -> dict[str, Any]:
    """Open mail notes visible to chair."""
    root, home = _ctx()
    return _result(chair, note_list_fn(root, home, chair))


@mcp.tool(annotations=_WRITE)
def note_ack(chair: str, note_id: str, action: str) -> dict[str, Any]:
    """Set ack on a mail note this chair can see."""
    root, home = _ctx()
    return _result(chair, note_ack_fn(root, home, chair, note_id, action))


@mcp.tool(annotations=_WRITE)
def note_gate(
    chair: str,
    note_id: str,
    gate: str,
    gate_note: str | None = None,
) -> dict[str, Any]:
    """Set gate and optional gate_note on a mail note. Nexus only."""
    root, home = _ctx()
    return _result(
        chair,
        note_gate_fn(root, home, chair, note_id, gate, gate_note=gate_note),
    )


@mcp.tool(annotations=_DELETE)
def note_remove(chair: str, note_id: str) -> dict[str, Any]:
    """Delete a mail note this chair authored."""
    root, home = _ctx()
    return _result(chair, note_remove_fn(root, home, chair, note_id))


@mcp.tool(annotations=_WRITE)
def now_view(chair: str) -> dict[str, Any]:
    """A nexus's pack in one call: each direct child's Forefront with its own children, the open agenda rows for this nexus and every chair below it, and open mail. Records an ack of shown on notes intended for it. Nexus only; a node uses status_get and agenda_list."""
    root, home = _ctx()
    return _result(chair, now_view_fn(root, home, chair))


@mcp.tool(annotations=_CREATE)
def agenda_post(
    chair: str,
    text: str,
    due: str | None = None,
    until: str | None = None,
    node: str | None = None,
) -> dict[str, Any]:
    """Post one agenda row. With due (YYYY-MM-DD) it is a calendar item; until makes it a window, both days inclusive. Without due it is a task at the bottom of the list. With node, a nexus posts it for a chair below it, and that chair can change or close it. Author is forced to chair."""
    root, home = _ctx()
    return _result(chair, agenda_post_fn(root, home, chair, text, due=due, until=until, node=node))


@mcp.tool(annotations=_WRITE)
def agenda_update(
    chair: str,
    item_id: str,
    text: str | None = None,
    due: str | None = None,
    until: str | None = None,
    node: str | None = None,
) -> dict[str, Any]:
    """Change an agenda row this chair authored or that was posted for it. The root nexus may change any row. Omitted fields stay. An empty due clears the date and puts the row at the bottom of the task list; an empty until drops the window. node changes who the row is for, author or root only; empty clears it."""
    root, home = _ctx()
    return _result(
        chair,
        agenda_update_fn(root, home, chair, item_id, text=text, due=due, until=until, node=node),
    )


@mcp.tool(annotations=_WRITE)
def agenda_close(chair: str, item_id: str) -> dict[str, Any]:
    """Close an agenda row this chair authored or that was posted for it. The root nexus may close any row. Reading never closes a row."""
    root, home = _ctx()
    return _result(chair, agenda_close_fn(root, home, chair, item_id))


@mcp.tool(annotations=_WRITE)
def agenda_reorder(chair: str, order: list[str]) -> dict[str, Any]:
    """Root nexus only. Move the named tasks to the top of the task list in that order. The rest keep their order below."""
    root, home = _ctx()
    return _result(chair, agenda_reorder_fn(root, home, chair, order))


@mcp.tool(annotations=_READ)
def agenda_list(chair: str, scope: str = "all") -> dict[str, Any]:
    """Read the agenda. scope all is the whole install; scope mine is only rows this chair posted or that were posted for it. Calendar items come in buckets (overdue, due_soon, before_sunday, next_week, later), each counted once; next is the single soonest. Tasks come in list order."""
    root, home = _ctx()
    return _result(chair, agenda_list_fn(root, home, chair, scope))


def run(root: Path, home: Path) -> None:
    set_context(root, home)
    keep_page_up(root, home)
    mcp.run()
