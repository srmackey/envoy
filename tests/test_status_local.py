"""A chair saves its status by hand while Envoy is down. Reads show it, the next write imports it."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from tests.test_status_scope import _put, _subscribed_coast

from envoy import server
from envoy.mapfile import open_chair
from envoy.status_store import local_path, status_get


def _save(root: Path, home: Path, chair: str, payload: object, *, age: int = 0) -> Path:
    ref = open_chair(root, chair, home)
    path = local_path(ref.home, ref.slug)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(payload if isinstance(payload, str) else json.dumps(payload), encoding="utf-8")
    if age:
        then = path.stat().st_mtime - age
        os.utime(path, (then, then))
    return path


def test_a_local_save_is_read_by_the_chair_and_its_parent(tmp_path: Path, home: Path) -> None:
    root = _subscribed_coast(tmp_path)
    _put(root, home, "harbor", "the inner harbor")
    _put(root, home, "harbor/dock", "paint the dock")
    path = _save(root, home, "harbor/dock", {"forefront": "fix the rail", "next_steps": ["sand it"]})
    own = status_get(root, home, "harbor/dock")["document"]
    assert (own["forefront"], own["next_steps"], own["version"]) == ("fix the rail", ["sand it"], 2)
    assert status_get(root, home, "harbor", node="harbor/dock")["document"]["forefront"] == "fix the rail"
    harbor = status_get(root, home, "nexus", node="harbor")["document"]
    assert harbor["children"][0]["forefront"] == "fix the rail"
    assert path.is_file()


def test_a_local_save_stands_in_for_a_status_never_written(tmp_path: Path, home: Path) -> None:
    root = _subscribed_coast(tmp_path)
    _save(root, home, "harbor/dock", {"forefront": "fix the rail"})
    assert status_get(root, home, "harbor/dock")["document"]["version"] == 1


def test_the_next_write_imports_it_once(tmp_path: Path, home: Path) -> None:
    root = _subscribed_coast(tmp_path)
    _put(root, home, "harbor/dock", "paint the dock")
    path = _save(root, home, "harbor/dock", {"forefront": "fix the rail", "where_i_left_off": ["painted"]})
    got = _put(root, home, "harbor/dock", "oil the hinges")
    assert got["document"]["version"] == 3
    assert got["imported_local_status"]["forefront"] == "fix the rail"
    assert got["imported_local_status"]["where_i_left_off"] == ["painted"]
    assert not path.exists()
    assert [p.name for p in path.parent.iterdir()] == ["dock.json"]
    assert status_get(root, home, "harbor/dock")["document"]["forefront"] == "oil the hinges"
    assert "imported_local_status" not in _put(root, home, "harbor/dock", "rest")


def test_a_save_older_than_the_record_does_not_win(tmp_path: Path, home: Path) -> None:
    root = _subscribed_coast(tmp_path)
    path = _save(root, home, "harbor/dock", {"forefront": "fix the rail"}, age=3600)
    ref = open_chair(root, "harbor/dock", home)
    record = path.with_name(f"{ref.slug}.json")
    record.write_text(json.dumps({"node": "harbor/dock", "author": "harbor/dock", "version": 4,
                                  "updated": "2999-01-01T00:00:00Z", "forefront": "oil the hinges"}))
    assert status_get(root, home, "harbor/dock")["document"]["forefront"] == "oil the hinges"


def test_a_local_save_keeps_the_outside_write_it_covered(tmp_path: Path, home: Path) -> None:
    root = _subscribed_coast(tmp_path)
    _put(root, home, "harbor", "dock painted", node="harbor/dock")
    _save(root, home, "harbor/dock", {"forefront": "fix the rail"})
    got = _put(root, home, "harbor/dock", "oil the hinges")
    assert got["replaced_outside_write"]["forefront"] == "dock painted"


@pytest.mark.parametrize("payload", ["{not json", [], {"next_steps": ["x"]}, {"forefront": "x", "open_loops": "y"}])
def test_an_unusable_file_is_reported_and_kept(tmp_path: Path, home: Path, payload: object) -> None:
    root = _subscribed_coast(tmp_path)
    _put(root, home, "harbor/dock", "paint the dock")
    path = _save(root, home, "harbor/dock", payload)
    server.set_context(root, home)
    shown = server.status_get("harbor/dock")
    assert shown["document"]["forefront"] == "paint the dock"
    assert shown["local_status_unreadable"]["path"] == str(path)
    wrote = server.status_put("harbor/dock", "fix the rail", [], [], [])
    assert wrote["ok"] is True
    assert path.is_file()
