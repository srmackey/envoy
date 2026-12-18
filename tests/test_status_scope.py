"""Status scope: a chair reads its own, a nexus reads its direct children,
and a nexus writes below itself on the principal's direction."""

from __future__ import annotations

from pathlib import Path

from tests.test_address import _coast, _project

from envoy import server
from envoy.mapfile import open_chair
from envoy.status_store import outside_write, status_get, status_put


def _subscribed_coast(tmp_path: Path) -> Path:
    root = _coast(tmp_path)
    for folder in ("ledger", "harbor", "pier"):
        _project(root / folder)
    return root


def _put(root: Path, home: Path, chair: str, forefront: str, **kw) -> dict:
    return status_put(root, home, chair, forefront, ["left"], ["next"], [], **kw)


def test_nexus_reads_direct_children_only(tmp_path: Path, home: Path) -> None:
    root = _subscribed_coast(tmp_path)
    _put(root, home, "coast/ledger", "count the tide")
    _put(root, home, "harbor", "the inner harbor")
    _put(root, home, "harbor/dock", "paint the dock")
    assert status_get(root, home, "nexus", node="coast/ledger")["ok"] is True
    assert status_get(root, home, "nexus", node="harbor")["ok"] is True
    assert status_get(root, home, "nexus", node="harbor/dock")["error"] == "forbidden"
    assert status_get(root, home, "harbor", node="harbor/dock")["ok"] is True


def test_siblings_and_children_cannot_read_across(tmp_path: Path, home: Path) -> None:
    root = _subscribed_coast(tmp_path)
    _put(root, home, "harbor", "the inner harbor")
    _put(root, home, "pier/skiff", "row out")
    assert status_get(root, home, "pier", node="harbor")["error"] == "forbidden"
    assert status_get(root, home, "harbor/dock", node="harbor")["error"] == "forbidden"
    assert status_get(root, home, "pier/dock", node="pier/skiff")["error"] == "forbidden"


def test_directed_write_reaches_a_grandchild(tmp_path: Path, home: Path) -> None:
    root = _subscribed_coast(tmp_path)
    got = _put(root, home, "nexus", "dock painted, next the rail", node="harbor/dock")
    assert got["ok"] is True
    assert got["document"]["node"] == "harbor/dock"
    assert got["document"]["author"] == "coast"
    own = status_get(root, home, "harbor/dock")
    assert own["document"]["forefront"] == "dock painted, next the rail"


def test_directed_write_into_a_sensitive_chair_needs_confirmation(tmp_path: Path, home: Path) -> None:
    root = _subscribed_coast(tmp_path)
    refused = _put(root, home, "nexus", "row out", node="pier/skiff")
    assert refused == {"ok": False, "error": "confirm_sensitive", "node": "pier/skiff"}
    assert status_get(root, home, "pier/skiff")["error"] == "missing_status"
    landed = _put(root, home, "nexus", "row out", node="pier/skiff", confirmed=True)
    assert landed["ok"] is True


def test_only_an_ancestor_nexus_may_write_another_chair(tmp_path: Path, home: Path) -> None:
    root = _subscribed_coast(tmp_path)
    assert _put(root, home, "pier", "x", node="harbor/dock")["error"] == "forbidden"
    assert _put(root, home, "coast/ledger", "x", node="harbor/dock")["error"] == "forbidden"
    assert _put(root, home, "harbor/dock", "x", node="harbor")["error"] == "forbidden"


def test_outside_write_is_noticed_until_the_chair_writes_its_own(tmp_path: Path, home: Path) -> None:
    root = _subscribed_coast(tmp_path)
    _put(root, home, "harbor/dock", "paint the dock")
    dock = open_chair(root, "harbor/dock", home)
    assert outside_write(dock) is None

    _put(root, home, "harbor", "dock painted", node="harbor/dock")
    notice = outside_write(dock)
    assert notice is not None
    assert notice["by"] == "harbor"
    assert notice["version"] == 2

    server.set_context(root, home)
    shown = server.status_get("harbor/dock")
    assert shown["status_changed_from_outside"]["by"] == "harbor"

    mine = _put(root, home, "harbor/dock", "fix the rail")
    assert mine["replaced_outside_write"]["by"] == "harbor"
    assert mine["replaced_outside_write"]["forefront"] == "dock painted"
    assert outside_write(dock) is None
    assert "status_changed_from_outside" not in server.status_get("harbor/dock")


def test_a_nexus_status_carries_its_children_as_they_stand(tmp_path: Path, home: Path) -> None:
    root = _subscribed_coast(tmp_path)
    _put(root, home, "harbor", "the inner harbor")
    _put(root, home, "harbor/dock", "paint the dock")
    _put(root, home, "nexus", "the coast")
    harbor = status_get(root, home, "nexus", node="harbor")["document"]
    assert harbor["children"] == [
        {"node": "harbor/dock", "forefront": "paint the dock", "updated": harbor["children"][0]["updated"]},
    ]
    _put(root, home, "harbor/dock", "fix the rail")
    coast = status_get(root, home, "nexus")["document"]
    by_node = {entry["node"]: entry for entry in coast["children"]}
    assert set(by_node) == {"harbor", "pier", "coast/ledger"}
    assert by_node["harbor"]["children"][0]["forefront"] == "fix the rail"
    assert by_node["coast/ledger"]["forefront"] is None


def test_now_view_chair_lines_come_composed(tmp_path: Path, home: Path) -> None:
    from envoy.now import now_view

    root = _subscribed_coast(tmp_path)
    (root / "FOCUS.md").write_text(
        "# FOCUS\nupdated: 2026-12-17\n\n## This week\n\n"
        "1. **Harbor work** · due: none · node: harbor\n"
        "2. **Dock work** · due: none · node: harbor/dock\n",
        encoding="utf-8",
    )
    _put(root, home, "harbor", "the inner harbor")
    _put(root, home, "harbor/dock", "paint the dock")
    got = now_view(root, home, "nexus", read_only=True)
    harbor = next(row for row in got["forefronts"] if row["node"] == "harbor")
    assert harbor["children"][0]["forefront"] == "paint the dock"
    lines = {row["text"]: row for row in got["lines"]}
    assert lines["Harbor work"]["forefront"] == "the inner harbor"
    assert lines["Dock work"]["out_of_scope"] is True
    assert lines["Dock work"]["forefront"] is None
