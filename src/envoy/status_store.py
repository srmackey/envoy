from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from envoy.address import _join, load_tree, read_nexus
from envoy.mapfile import Chair, known_chairs, load_project, open_chair

_MAX_DEPTH = 32


def _stamp(when: datetime) -> str:
    return when.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _now() -> str:
    return _stamp(datetime.now(timezone.utc))


def _path(home: Path, name: str) -> Path:
    return home / "status" / f"{name}.json"


def local_path(home: Path, name: str) -> Path:
    """Where a chair saves its status by hand while Envoy is down, beside the record."""
    return home / "status" / f"{name}.local.json"


def _subscribed(root: Path, chair: str, service: str) -> bool:
    proj = load_project(root, chair)
    services = (proj or {}).get("services") or []
    return service in services


def _load_stored(ref: Chair) -> dict[str, Any] | None:
    path = _path(ref.home, ref.slug)
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _lines(value: Any) -> list[str] | None:
    if value is None:
        return []
    if isinstance(value, list) and all(isinstance(item, str) for item in value):
        return value
    return None


def _load_local(ref: Chair) -> tuple[dict[str, Any] | None, str | None]:
    """The chair's hand-saved status, as (document, problem). Both None when there is no file.

    The file holds the status_put fields. It is always the chair's own write, and its time is
    the file's, so nothing the writer has to remember can make it look newer than it is.
    """
    path = local_path(ref.home, ref.slug)
    try:
        raw = json.loads(path.read_text(encoding="utf-8-sig"))
        saved = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)
    except FileNotFoundError:
        return None, None
    except (OSError, ValueError):
        return None, "not readable as JSON"
    if not isinstance(raw, dict):
        return None, "not a JSON object"
    forefront = raw.get("forefront")
    if not isinstance(forefront, str) or not forefront.strip():
        return None, "forefront is missing"
    document: dict[str, Any] = {
        "node": ref.address,
        "author": ref.address,
        "version": 0,
        "updated": _stamp(saved),
        "forefront": forefront,
    }
    for field in ("where_i_left_off", "next_steps", "open_loops"):
        lines = _lines(raw.get(field))
        if lines is None:
            return None, f"{field} is not a list of strings"
        document[field] = lines
    if raw.get("repo"):
        document["repo"] = str(raw["repo"])
    return document, None


def _load(ref: Chair) -> dict[str, Any] | None:
    """The chair's current status: the record, or a local save made after it.

    Reading never writes. The next status_put imports the local save and removes the file.
    """
    stored = _load_stored(ref)
    local, _ = _load_local(ref)
    if local is None:
        return stored
    if stored is None:
        return {**local, "version": 1}
    if str(local["updated"]) < str(stored.get("updated") or ""):
        # Left over from before the record was last written.
        return stored
    return {**local, "version": int(stored.get("version") or 0) + 1}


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


def child_addresses(root: Path, ref: Chair) -> list[str]:
    """Direct children of a nexus, in roster order. Empty for a node."""
    if not ref.is_nexus:
        return []
    tree = load_tree(root)
    if tree is None:
        return sorted(name for name in known_chairs(root) if name != "nexus")
    nexus = tree.nexuses.get(ref.address)
    if nexus is None:
        return []
    out: list[str] = []
    for row in nexus.nodes:
        if row.kind == "nexus":
            child = read_nexus(_join(nexus.folder, row.path))
            if child is not None:
                out.append(child.name.casefold())
        else:
            out.append(f"{ref.address}/{row.name.casefold()}")
    return out


def compose(root: Path, home: Path, ref: Chair, *, skip: str | None = None, depth: int = 0) -> list[dict[str, Any]]:
    """Each direct child's current lines, read now. A child nexus carries its own children.

    Nothing here is a copy: a parent always sees what its children say at the moment of the read.
    """
    if depth >= _MAX_DEPTH:
        return []
    entries: list[dict[str, Any]] = []
    for address in child_addresses(root, ref):
        if skip and address == skip:
            continue
        child = open_chair(root, address, home)
        if child is None:
            continue
        document = _load(child) or {}
        entry: dict[str, Any] = {
            "node": child.address,
            "forefront": document.get("forefront"),
            "updated": document.get("updated"),
        }
        if document.get("repo"):
            entry["repo"] = document["repo"]
        if child.is_nexus:
            entry["children"] = compose(root, home, child, depth=depth + 1)
        entries.append(entry)
    return entries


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
    """Merge what this chair should know about its own status into any tool result."""
    merged = dict(result)
    notice = outside_write(ref)
    if notice is not None:
        merged["status_changed_from_outside"] = notice
    _, problem = _load_local(ref)
    if problem is not None:
        merged["local_status_unreadable"] = {
            "path": str(local_path(ref.home, ref.slug)),
            "problem": problem,
        }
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
    stored = _load_stored(target)
    local, _ = _load_local(target)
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
    if local is not None:
        # The record now follows the local save, so the file goes. Hand back what it said.
        local_path(target.home, target.slug).unlink(missing_ok=True)
        result["imported_local_status"] = {
            key: value for key, value in local.items() if key not in ("node", "author", "version")
        }
    if not directed and stored is not None:
        prior_author = str(stored.get("author") or "")
        if prior_author and prior_author != target.address:
            # The chair just overwrote a write made from above. Show what it replaced.
            result["replaced_outside_write"] = {
                "by": prior_author,
                "at": stored.get("updated"),
                "version": stored.get("version"),
                "forefront": stored.get("forefront"),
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
    if target.is_nexus:
        # A nexus's status includes its children as they stand now.
        document = {**document, "children": compose(root, home, target)}
    return {"ok": True, "document": document}
