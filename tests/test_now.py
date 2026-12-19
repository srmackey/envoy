"""The pack: a nexus reads its chairs' status, the agenda under it, and its mail in one call."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from tests.test_address import _coast, _project
from tests.test_status_scope import _put

from envoy.agenda_store import agenda_post
from envoy.notes_store import note_post
from envoy.now import now_view

WED = date(2026, 12, 2)


def _bulletin(tmp_path: Path) -> Path:
    root = _coast(tmp_path)
    for folder in (root, root / "ledger", root / "harbor", root / "harbor" / "dock"):
        _project(folder)
        (folder / "project.yaml").write_text("services:\n- status\n- mail\n- agenda\n", encoding="utf-8")
    return root


def test_the_pack_is_chairs_agenda_and_mail(tmp_path: Path, home: Path) -> None:
    root = _bulletin(tmp_path)
    _put(root, home, "harbor", "the inner harbor")
    _put(root, home, "harbor/dock", "paint the dock")
    agenda_post(root, home, "coast/ledger", "Count the tide", due="2026-12-01")
    agenda_post(root, home, "nexus", "Oil the hinges", node="harbor/dock")
    note_post(root, home, chair="harbor", intended_for="coast", inbox="inbox/letter.md", why="export")
    got = now_view(root, home, "nexus", today=WED)
    assert set(got) == {"ok", "today", "forefronts", "agenda", "mail"}
    harbor = next(row for row in got["forefronts"] if row["node"] == "harbor")
    assert harbor["children"][0]["forefront"] == "paint the dock"
    assert got["agenda"]["counts"]["overdue"] == 1
    assert got["agenda"]["next"]["text"] == "Count the tide"
    assert [row["text"] for row in got["agenda"]["tasks"]] == ["Oil the hinges"]
    assert got["mail"][0]["ack"]["action"] == "shown"


def test_a_child_nexus_sees_only_the_agenda_under_it(tmp_path: Path, home: Path) -> None:
    root = _bulletin(tmp_path)
    agenda_post(root, home, "coast/ledger", "Count the tide")
    agenda_post(root, home, "nexus", "Call the pilot")
    agenda_post(root, home, "nexus", "Oil the hinges", node="harbor/dock")
    agenda_post(root, home, "harbor/dock", "Paint the hull")
    agenda_post(root, home, "harbor", "Walk the quay")
    tasks = now_view(root, home, "harbor", today=WED)["agenda"]["tasks"]
    assert [row["text"] for row in tasks] == ["Oil the hinges", "Paint the hull", "Walk the quay"]


def test_a_node_has_no_pack(tmp_path: Path, home: Path) -> None:
    root = _bulletin(tmp_path)
    assert now_view(root, home, "harbor/dock") == {"ok": False, "error": "nexus_only"}


def test_leftover_board_files_are_not_read(tmp_path: Path, home: Path) -> None:
    root = _bulletin(tmp_path)
    roster = root / "nexus.md"
    roster.write_text(roster.read_text(encoding="utf-8").replace("\n\n", "\nfocus: harbor\n\n", 1), encoding="utf-8")
    for folder in (root, root / "harbor"):
        (folder / "FOCUS.md").write_text(
            "# FOCUS\nupdated: 2026-12-01\n\n## This week\n\n1. **Old line** · due: none · node: none\n",
            encoding="utf-8",
        )
    got = now_view(root, home, "nexus", today=WED)
    assert "Old line" not in str(got)
    assert "harbor" in [row["node"] for row in got["forefronts"]]
