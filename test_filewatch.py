import hashlib

import filewatch


def make_folder(tmp_path):
    """Create a temp folder with two files and one subfolder file."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    (tmp_path / "a.txt").write_text("alpha")
    (tmp_path / "b.txt").write_text("bravo")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "c.txt").write_text("charlie")
    return tmp_path


def test_hash_file_matches_hashlib(tmp_path):
    f = tmp_path / "x.txt"
    f.write_text("hello")
    expected = hashlib.sha256(b"hello").hexdigest()
    assert filewatch.hash_file(f) == expected


def test_hash_file_missing_returns_none(tmp_path):
    assert filewatch.hash_file(tmp_path / "nope.txt") is None


def test_snapshot_includes_subfolders(tmp_path):
    folder = make_folder(tmp_path)
    snap = filewatch.build_snapshot(folder)
    assert set(snap) == {"a.txt", "b.txt", "sub/c.txt"}


def test_snapshot_missing_folder_returns_none(tmp_path):
    assert filewatch.build_snapshot(tmp_path / "missing") is None


def test_unchanged_folder_has_no_changes(tmp_path):
    folder = make_folder(tmp_path)
    old = filewatch.build_snapshot(folder)
    new = filewatch.build_snapshot(folder)
    changes = filewatch.compare_snapshots(old, new)
    assert changes == {"added": [], "modified": [], "deleted": []}


def test_detects_added_file(tmp_path):
    folder = make_folder(tmp_path)
    old = filewatch.build_snapshot(folder)
    (folder / "new.txt").write_text("new")
    changes = filewatch.compare_snapshots(old, filewatch.build_snapshot(folder))
    assert changes["added"] == ["new.txt"]
    assert changes["modified"] == [] and changes["deleted"] == []


def test_detects_modified_file_in_subfolder(tmp_path):
    folder = make_folder(tmp_path)
    old = filewatch.build_snapshot(folder)
    (folder / "sub" / "c.txt").write_text("charlie!")
    changes = filewatch.compare_snapshots(old, filewatch.build_snapshot(folder))
    assert changes["modified"] == ["sub/c.txt"]
    assert changes["added"] == [] and changes["deleted"] == []


def test_detects_deleted_file(tmp_path):
    folder = make_folder(tmp_path)
    old = filewatch.build_snapshot(folder)
    (folder / "b.txt").unlink()
    changes = filewatch.compare_snapshots(old, filewatch.build_snapshot(folder))
    assert changes["deleted"] == ["b.txt"]
    assert changes["added"] == [] and changes["modified"] == []


def test_baseline_save_and_load_roundtrip(tmp_path):
    folder = make_folder(tmp_path / "data")
    snap = filewatch.build_snapshot(folder)
    baseline_path = tmp_path / "baseline.json"
    assert filewatch.save_baseline(snap, "sha256", baseline_path)
    loaded = filewatch.load_baseline(baseline_path)
    assert loaded["algorithm"] == "sha256"
    assert loaded["files"] == snap
