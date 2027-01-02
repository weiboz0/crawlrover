"""Repository checks. Standard library only.

No arguments: check the working files and every commit not yet on main. Run before pushing.
--pr BASE: check the pushed branch before merging. Load this file from main's commit BASE for
that, so a branch cannot weaken its own gate (see docs/development-workflow.md, step 6).
"""

import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import PurePosixPath

MAIN = "refs/remotes/origin/main"
SECRET_NAMES = {".gh-token", "id_rsa", "id_ed25519"}
SECRET_SUFFIXES = {".pem", ".key"}
SECRET_WORDS = re.compile("token|secret|credential")
# Source files and folders match whole words only: apiToken.py is refused, tokenizer.py is not.
SECRET_WHOLE_WORDS = re.compile("(?<![a-z])(token|secret|credential)s?(?![a-z])")
SOURCE_SUFFIXES = {".py", ".md", ".html", ".js", ".css", ".sh"}
MEDIA_AND_WEIGHT_SUFFIXES = {
    ".mp4", ".m4v", ".mkv", ".mov", ".avi", ".webm", ".h264", ".h265", ".hevc",
    ".pt", ".pth", ".onnx", ".tflite", ".safetensors", ".gguf",
}  # fmt: skip
CONFLICT_MARKERS = r"^(<{7}|>{7})( |$)"


class GuardError(Exception):
    pass


def git(*args: str, ok: tuple[int, ...] = (0,)) -> str:
    result = subprocess.run(["git", *args], capture_output=True, text=True, check=False)
    if result.returncode not in ok:
        raise GuardError(f"git {args[0]} failed: {result.stderr.strip()}")
    return result.stdout


def split(listing: str) -> set[str]:
    return {path for path in listing.split("\0") if path}


def private_failures(paths: set[str], where: str = "") -> list[str]:
    failures = []
    for path in sorted(paths):
        parts = PurePosixPath(path.lower())
        words = SECRET_WHOLE_WORDS if parts.suffix in SOURCE_SUFFIXES else SECRET_WORDS
        *folders, name = re.sub("(?<=[a-z0-9])(?=[A-Z])", "_", path).lower().split("/")
        if (
            parts.name in SECRET_NAMES
            or parts.suffix in SECRET_SUFFIXES
            or any(part.startswith(".env") for part in parts.parts)
            or words.search(name)
            or any(SECRET_WHOLE_WORDS.search(folder) for folder in folders)
        ):
            failures.append(f"secret-like file{where}: {path}")
        if parts.parts[0] in ("data", "models") or parts.suffix in MEDIA_AND_WEIGHT_SUFFIXES:
            failures.append(f"footage, dataset or model file{where}: {path}")
    return failures


def history_failures(base: str, head: str) -> list[str]:
    """Find private files in any new commit: deleting one later does not unpublish it."""
    listing = git(
        "log", "-z", "-m", "--format=", "--name-only", "--no-renames", "--diff-filter=AMT",
        f"{base}..{head}",
    )  # fmt: skip
    return private_failures(split(listing), " in branch history")


def number_failures(paths: set[str]) -> list[str]:
    pattern = re.compile(r"(docs/(?:plans|designs)/\d{3})-[^/]+\.md")
    numbers = Counter(match[1] for path in paths if (match := pattern.fullmatch(path)))
    return [f"duplicate number: {number}" for number, count in sorted(numbers.items()) if count > 1]


def marker_failures(*searches: list[str]) -> list[str]:
    found: set[str] = set()
    for search in searches:
        listing = git("grep", "-lIE", *search, ok=(0, 1)).splitlines()
        found.update(path.removeprefix(f"{search[-1]}:") for path in listing)  # Drop the commit.
    return [f"conflict marker: {path}" for path in sorted(found)]


def check_before_push() -> list[str]:
    # Staged files count even when deleted from disk, because a commit would include them.
    paths = split(git("ls-files", "-z", "--cached", "--others", "--exclude-standard"))
    return (
        private_failures(paths)
        + number_failures(paths)
        + marker_failures(
            ["--untracked", "-e", CONFLICT_MARKERS], ["--cached", "-e", CONFLICT_MARKERS]
        )
        + history_failures(MAIN, "HEAD")
    )


def check_pushed_branch(base: str) -> list[str]:
    branch = git("symbolic-ref", "-q", "--short", "HEAD", ok=(0, 1)).strip()
    if branch in ("", "main"):
        raise GuardError("check out the PR branch first")
    pushed = f"refs/remotes/origin/{branch}"
    git("fetch", "-q", "origin", f"+refs/heads/main:{MAIN}", f"+refs/heads/{branch}:{pushed}")
    head = git("rev-parse", "HEAD").strip()
    if base != git("rev-parse", MAIN).strip():
        raise GuardError("BASE is not the current origin/main commit; start this step again")
    if head != git("rev-parse", pushed).strip():
        raise GuardError(f"HEAD is not the pushed origin/{branch}; push or pull first")
    # Requiring an up-to-date branch means the commit CI tested is exactly what will land.
    if git("merge-base", head, base).strip() != base:
        raise GuardError("main has moved; merge origin/main into the branch and rerun the checks")
    print(f"head {head}\nbase {base}")
    paths = split(git("ls-tree", "-r", "-z", "--name-only", head))
    return (
        private_failures(paths)
        + number_failures(paths)
        + marker_failures(["-e", CONFLICT_MARKERS, head])
        + history_failures(base, head)
    )


def main(args: list[str]) -> int:
    if args and (len(args) != 2 or args[0] != "--pr"):
        print("usage: guard.py [--pr BASE]", file=sys.stderr)
        return 2
    try:
        # Git lists only the current folder, so start from the top.
        os.chdir(git("rev-parse", "--show-toplevel").rstrip("\n"))
        failures = check_pushed_branch(args[1]) if args else check_before_push()
    except GuardError as error:
        failures = [str(error)]
    for failure in failures:
        print(f"FAIL: {failure}")
    if any("in branch history" in failure for failure in failures):
        print("Deleting the file is not enough. If it was pushed, replace any exposed secret.")
    if not failures:
        print("guard: OK")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
