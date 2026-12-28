from __future__ import annotations

import json

import pytest

from renewal_elf.state import StateStore, StateError, empty_state, sha256_file, sha256_text


def test_missing_state_is_empty(tmp_path):
    store = StateStore(tmp_path / "home")
    assert store.load() == empty_state()


def test_save_is_atomic_and_leaves_no_tmp(tmp_path):
    store = StateStore(tmp_path / "home")
    store.ensure_dirs()
    state = store.load()
    state["run_seq"] = 3
    store.save(state)
    assert not list(store.home.glob("*.tmp"))
    assert json.loads(store.state_path.read_text(encoding="utf-8"))["run_seq"] == 3
    assert store.load()["run_seq"] == 3


def test_corrupt_state_raises_and_is_not_overwritten(tmp_path):
    store = StateStore(tmp_path / "home")
    store.ensure_dirs()
    store.state_path.write_text("{not json", encoding="utf-8")
    with pytest.raises(StateError):
        store.load()
    assert store.state_path.read_text(encoding="utf-8") == "{not json"


def test_unexpected_shape_raises(tmp_path):
    store = StateStore(tmp_path / "home")
    store.ensure_dirs()
    store.state_path.write_text('{"hello": 1}', encoding="utf-8")
    with pytest.raises(StateError):
        store.load()


def test_hash_helpers(tmp_path):
    p = tmp_path / "x.txt"
    p.write_text("hello", encoding="utf-8")
    assert sha256_file(p) == sha256_text("hello")
    assert len(sha256_text("hello")) == 64


def test_archive_moves_and_keeps_bytes(tmp_path):
    store = StateStore(tmp_path / "home")
    store.ensure_dirs()
    src = store.inbox_dir / "quote.txt"
    src.write_text("data", encoding="utf-8")
    target = store.archive(src, 1)
    assert not src.exists()
    assert target.read_text(encoding="utf-8") == "data"
    assert target.name == "r0001_quote.txt"
