from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from envoy.mapfile import Chair, load_project, open_chair

_MAX_DEPTH = 32


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _path(home: Path, name: str) -> Path:
    return home / "status" / f"{name}.json"


def _subscribed(root: Path, chair: str, service: str) -> bool:
    proj = load_project(root, chair)
    services = (proj or {}).get("services") or []
    return service in services


def _load(ref: Chair) -> dict[str, Any] | None:
    path = _path(ref.home, ref.slug)
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _ancestors(root: Path, home: Path, ref: Chair) -> list[str]:
    """Addresses above this chair, nearest first."""
    found: list[str] = []
    current = ref
    while current.parent and len(found) < _MAX_DEPTH:
        if current.parent in found:
            break
        found.append(current.parent)
        above = open_chair(root, current.parent, home)
        if above is None:
            break
        current = above
    return found


def read_status(root: Path, home: Path, address: str) -> dict[str, Any] | None:
    """Unscoped read for the principal's own view page. Chairs use status_get."""
    ref = open_chair(root, address, home)
    if ref is None:
        return None
    return _load(ref)


def outside_write(ref: Chair) -> dict[str, Any] | None:
    """When another chair last wrote this chair's status, say who and when."""
    document = _load(ref)
    if document is None:
        return None
    author = str(document.get("author") or "")
    if not author or author == ref.address:
        return None
    return {
        "by": author,
        "at": document.get("updated"),
        "version": document.get("version"),
    }


def with_status_notice(result: dict[str, Any], ref: Chair) -> dict[str, Any]:
    """Merge the outside-write notice into any tool result for this chair."""
    notice = outside_write(ref)
    if notice is None:
        return result
    merged = dict(result)
    merged["status_changed_from_outside"] = notice
    return merged


def status_put(
    root: Path,
    home: Path,
    chair: str,
    forefront: str,
    where_i_left_off: list[str],
    next_steps: list[str],
    open_loops: list[str],
    repo: str | None = None,
    node: str | None = None,
    confirmed: bool = False,
) -> dict[str, Any]:
    caller = open_chair(root, chair, home)
    if caller is None:
        return {"ok": False, "error": "unknown_chair"}
    target = open_chair(root, node, home) if node else caller
    if target is None:
        return {"ok": False, "error": "unknown_chair"}
    directed = target.address != caller.address
    if directed:
        # A nexus writes below itself only on the principal's direction.
        if not caller.is_nexus or caller.address not in _ancestors(root, home, target):
            return {"ok": False, "error": "forbidden"}
        if target.sensitive and not confirmed:
            return {"ok": False, "error": "confirm_sensitive", "node": target.address}
    if not _subscribed(root, target.address, "status"):
        return {"ok": False, "error": "not_subscribed"}
    previous = _load(target)
    version = int((previous or {}).get("version") or 0) + 1
    document: dict[str, Any] = {
        "node": target.address,
        "author": caller.address,
        "version": version,
        "updated": _now(),
        "forefront": forefront,
        "where_i_left_off": list(where_i_left_off),
        "next_steps": list(next_steps),
        "open_loops": list(open_loops),
    }
    if repo:
        document["repo"] = repo
    path = _path(target.home, target.slug)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, indent=2), encoding="utf-8")
    result: dict[str, Any] = {"ok": True, "document": document}
    if not directed and previous is not None:
        prior_author = str(previous.get("author") or "")
        if prior_author and prior_author != target.address:
            # The chair just overwrote a write made from above. Show what it replaced.
            result["replaced_outside_write"] = {
                "by": prior_author,
                "at": previous.get("updated"),
                "version": previous.get("version"),
                "forefront": previous.get("forefront"),
            }
    return result


def status_get(
    root: Path,
    home: Path,
    chair: str,
    node: str | None = None,
) -> dict[str, Any]:
    caller = open_chair(root, chair, home)
    if caller is None:
        return {"ok": False, "error": "unknown_chair"}
    target = open_chair(root, node or chair, home)
    if target is None:
        return {"ok": False, "error": "unknown_chair"}
    if caller.address != target.address:
        # A chair reads its own status. A nexus also reads its direct children.
        if not caller.is_nexus or target.parent != caller.address:
            return {"ok": False, "error": "forbidden"}
    document = _load(target)
    if document is None:
        return {"ok": False, "error": "missing_status"}
    return {"ok": True, "document": document}
