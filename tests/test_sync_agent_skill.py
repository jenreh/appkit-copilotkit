"""Tests for scripts/sync_agent_skill.py."""

import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "sync_agent_skill.py"
_spec = importlib.util.spec_from_file_location("sync_agent_skill", SCRIPT)
sync_agent_skill = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sync_agent_skill)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


@pytest.fixture
def source(tmp_path: Path) -> Path:
    root = tmp_path / "source" / "known"
    write(root / "SKILL.md", "new")
    write(root / "references" / "scheduler.md", "jobs")
    write(root / ".DS_Store", "junk")
    return root


def test_mirror_copies_changes_and_removes_stale_files(
    tmp_path: Path, source: Path
) -> None:
    target = tmp_path / "target"
    write(target / "SKILL.md", "old")
    write(target / "references" / "removed.md", "stale")

    sync_agent_skill.mirror(source, target)

    files = {p.relative_to(target).as_posix() for p in target.rglob("*.*")}
    assert files == {"SKILL.md", "references/scheduler.md"}
    assert (target / "SKILL.md").read_text() == "new"


def test_mirror_refuses_a_target_that_is_not_a_skill(
    tmp_path: Path, source: Path
) -> None:
    target = tmp_path / "elsewhere"
    write(target / "keep.txt", "mine")

    with pytest.raises(FileNotFoundError):
        sync_agent_skill.mirror(source, target)

    assert (target / "keep.txt").read_text() == "mine"


def test_mirror_creates_a_new_skill(tmp_path: Path, source: Path) -> None:
    sync_agent_skill.mirror(source, tmp_path / "new")

    assert (tmp_path / "new" / "SKILL.md").read_text() == "new"


def test_sync_refuses_a_folder_without_the_plugin(tmp_path: Path, source: Path) -> None:
    with pytest.raises(FileNotFoundError):
        sync_agent_skill.sync(source.parent, tmp_path, lambda *_: None)


PARTS = [{"name": "code-simplifier"}]


def test_sync_mirrors_refreshes_and_rebuilds(tmp_path: Path, source: Path) -> None:
    repo = tmp_path / "agent-skills"
    target = repo / sync_agent_skill.TARGET
    lock = repo / "registry" / "lock.json"
    write(target / "known" / "SKILL.md", "old")
    write(target / "other" / "SKILL.md", "of another repository")
    write(source.parent / "added" / "SKILL.md", "added")
    write(lock, json.dumps({"items": {"jenreh-reflex": {"parts": PARTS}}}))
    commands: list[str] = []
    parts_at_build: list[object] = []

    def run(command: list[str], cwd: Path) -> None:
        assert cwd == repo
        assert (target / "known" / "SKILL.md").read_text() == "new"
        commands.append(" ".join(command[2:]))
        data = json.loads(lock.read_text())
        if command[2] == "lock":
            # skill-dojo 0.0.1 loses the parts of an edited plugin here.
            data["items"]["jenreh-reflex"]["parts"] = []
            write(lock, json.dumps(data))
        if command[2] == "build":
            parts_at_build.append(data["items"]["jenreh-reflex"]["parts"])

    sync_agent_skill.sync(source.parent, repo, run)

    assert commands == ["lock refresh --item jenreh-reflex", "build", "validate"]
    assert parts_at_build == [PARTS]
    assert (target / "added" / "SKILL.md").read_text() == "added"
    assert (target / "other" / "SKILL.md").read_text() == "of another repository"
