"""Run the real guard against throwaway Git repositories."""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def merge_gate() -> str:
    """The documented command that runs main's guard, so the docs are tested too."""
    workflow = (ROOT / "docs/development-workflow.md").read_text()
    return re.search(r"^ *(git fetch .*?guard\.py.*?--pr \S+)$", workflow, re.M | re.S)[1]


def git(cwd: Path, *args: str) -> str:
    identity = ("-c", "user.name=Test", "-c", "user.email=test@example.invalid")
    command = ["git", *identity, "-c", "commit.gpgsign=false", *args]
    return subprocess.run(command, cwd=cwd, check=True, capture_output=True, text=True).stdout


def write(repo: Path, path: str, text: str = "x\n") -> None:
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)


def commit(repo: Path, push: bool = True) -> None:
    git(repo, "add", "-A", "-f")
    git(repo, "commit", "-qm", "change")
    if push:
        git(repo, "push", "-q", "origin", "HEAD")


def run(repo: Path, command: str) -> tuple[int, str]:
    result = subprocess.run(["bash", "-c", command], cwd=repo, capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr


def before_push(repo: Path) -> tuple[int, str]:
    return run(repo, "python3 -I scripts/guard.py")


def before_merge(repo: Path, folder: str = ".") -> tuple[int, str]:
    return run(repo / folder, merge_gate())


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A clone on branch `feature`, whose main already has the guard and plan 001."""
    git(tmp_path, "init", "-q", "--bare", "-b", "main", "origin.git")
    git(tmp_path, "clone", "-q", "origin.git", "work")
    work = tmp_path / "work"
    git(work, "checkout", "-q", "-B", "main")
    (work / "scripts").mkdir()
    shutil.copy(ROOT / "scripts/guard.py", work / "scripts/guard.py")
    write(work, "docs/plans/001-first.md")
    commit(work)
    git(work, "checkout", "-q", "-b", "feature")
    return work


def advance_main(repo: Path, path: str) -> None:
    git(repo, "checkout", "-q", "main")
    write(repo, path)
    commit(repo)
    git(repo, "checkout", "-q", "feature")


def test_clean_branch_passes_and_prints_what_it_checked(repo):
    write(repo, "docs/plans/002-second.md")
    write(repo, "src/tokenizer.py")
    git(repo, "mv", "docs/plans/001-first.md", "docs/plans/001-renamed.md")
    assert before_push(repo)[0] == 0
    commit(repo)
    status, output = before_merge(repo)
    assert status == 0, output
    assert f"head {git(repo, 'rev-parse', 'HEAD').strip()}" in output
    assert f"base {git(repo, 'rev-parse', 'origin/main').strip()}" in output


@pytest.mark.parametrize(
    "path",
    [
        ".env.local",
        ".env/prod",
        ".gh-token",
        "api_token.txt",
        "apitoken.json",
        "secrets.py",
        "credentials.md",
        "githubToken.py",
        "clientCredentials.js",
        "credentials/rover.json",
        "keys/id_rsa",
        "keys/id_ed25519",
        "certs/rover.pem",
        "certs/rover.key",
        "Data/notes.txt",
        "models/readme.txt",
        "clip.MP4",
        "clip.webm",
        "src/model.onnx",
        "src/model.gguf",
    ],
)
def test_private_files_are_refused(repo, path):
    write(repo, path)
    status, output = before_push(repo)
    assert status == 1
    assert f"file: {path.lower()}" in output.lower()
    commit(repo)
    status, output = before_merge(repo)
    assert status == 1
    assert f"file: {path.lower()}" in output.lower()


def test_private_file_deleted_in_a_later_commit_is_refused(repo):
    write(repo, ".env")
    commit(repo)
    (repo / ".env").unlink()
    commit(repo)
    for status, output in (before_push(repo), before_merge(repo)):
        assert status == 1
        assert "in branch history: .env" in output


def test_private_file_renamed_away_or_added_in_a_merge_is_refused(repo):
    write(repo, "notes.txt")
    commit(repo)
    git(repo, "mv", "notes.txt", "secrets.txt")
    commit(repo)
    git(repo, "mv", "secrets.txt", "notes.txt")
    commit(repo)
    advance_main(repo, "other.txt")
    git(repo, "merge", "-q", "--no-commit", "--no-ff", "main")
    write(repo, "clip.mp4")
    commit(repo)
    git(repo, "rm", "-q", "clip.mp4")
    commit(repo)
    for status, output in (before_push(repo), before_merge(repo)):
        assert status == 1
        assert "in branch history: secrets.txt" in output
        assert "in branch history: clip.mp4" in output


def test_checks_cover_the_whole_repo_from_a_subfolder(repo):
    write(repo, "docs/plans/001-again.md")
    write(repo, "notes.md", "<" * 7 + " HEAD\n")
    commit(repo)
    for status, output in (
        run(repo / "docs", "python3 -I ../scripts/guard.py"),
        before_merge(repo, "docs"),
    ):
        assert status == 1
        assert "duplicate number: docs/plans/001" in output
        assert "conflict marker" in output and "notes.md" in output


def test_staged_conflict_marker_cleaned_on_disk_is_refused(repo):
    write(repo, "notes.md", "<" * 7 + " HEAD\n")
    git(repo, "add", "notes.md")
    write(repo, "notes.md", "clean\n")
    status, output = before_push(repo)
    assert status == 1
    assert "conflict marker: notes.md" in output


def test_staged_duplicate_plan_deleted_from_disk_is_refused(repo):
    write(repo, "docs/plans/001-again.md")
    git(repo, "add", "-A")
    (repo / "docs/plans/001-again.md").unlink()
    status, output = before_push(repo)
    assert status == 1
    assert "duplicate number: docs/plans/001" in output


def test_outdated_base_is_refused(repo):
    write(repo, "a.txt")
    commit(repo)
    old = git(repo, "rev-parse", "origin/main").strip()
    advance_main(repo, "other.txt")
    status, output = run(repo, f"python3 -I scripts/guard.py --pr {old}")
    assert status == 1
    assert "not the current origin/main" in output


def test_staged_private_file_deleted_from_disk_is_refused(repo):
    write(repo, ".env")
    git(repo, "add", "-f", ".env")
    (repo / ".env").unlink()
    status, output = before_push(repo)
    assert status == 1
    assert "secret-like file: .env" in output


def test_branch_must_include_current_main(repo):
    write(repo, "docs/plans/002-ours.md")
    commit(repo)
    advance_main(repo, "docs/plans/002-theirs.md")
    status, output = before_merge(repo)
    assert status == 1
    assert "main has moved" in output

    git(repo, "merge", "-q", "--no-edit", "main")
    git(repo, "push", "-q", "origin", "HEAD")
    status, output = before_merge(repo)
    assert status == 1
    assert "duplicate number: docs/plans/002" in output


def test_branch_cannot_weaken_its_own_gate(repo):
    write(repo, "scripts/guard.py", "print('guard: OK')\n")
    write(repo, ".env")
    commit(repo)
    assert before_push(repo)[0] == 0
    status, output = before_merge(repo)
    assert status == 1
    assert "secret-like file: .env" in output


def test_gate_fails_when_main_has_no_guard(repo):
    git(repo, "checkout", "-q", "main")
    git(repo, "rm", "-q", "scripts/guard.py")
    commit(repo)
    git(repo, "checkout", "-q", "feature")
    write(repo, "a.txt")
    commit(repo)
    assert before_merge(repo)[0] != 0


def test_unpushed_commit_and_detached_head_are_refused(repo):
    write(repo, "a.txt")
    commit(repo)
    write(repo, "b.txt")
    commit(repo, push=False)
    status, output = before_merge(repo)
    assert status == 1
    assert "push or pull first" in output
    git(repo, "checkout", "-q", "--detach")
    assert "check out the PR branch" in before_merge(repo)[1]


@pytest.mark.parametrize("marker", ["<" * 7 + " HEAD", "<" * 7, ">" * 7 + " main"])
def test_conflict_marker_is_refused(repo, marker):
    write(repo, "notes.md", marker + "\n")
    status, output = before_push(repo)
    assert status == 1
    assert "conflict marker: notes.md" in output
    commit(repo)
    status, output = before_merge(repo)
    assert status == 1
    assert "conflict marker: notes.md" in output


def test_unreachable_origin_and_bad_arguments_fail(repo):
    assert run(repo, "python3 -I scripts/guard.py --nope")[0] == 2
    git(repo, "remote", "set-url", "origin", "missing.git")
    assert before_merge(repo)[0] != 0
    assert run(repo, "python3 -I scripts/guard.py --pr main")[0] == 1
