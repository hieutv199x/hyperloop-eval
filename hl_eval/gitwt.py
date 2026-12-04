"""Git and throwaway-worktree helpers shared by grade and gate-check.

Everything that runs tests does so in a detached worktree under a temp dir, so
the user's checkout is never modified.
"""
from __future__ import annotations

import fnmatch
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path, PurePosixPath

from .task import load_task


def git(repo: Path, *args: str) -> str:
    p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if p.returncode != 0:
        raise ValueError(f"git {' '.join(args)} failed: {p.stderr.strip() or p.stdout.strip()}")
    return p.stdout


@contextmanager
def worktree(repo_dir: Path, sha: str):
    tmp = Path(tempfile.mkdtemp(prefix="hl-eval-"))
    wt = tmp / "wt"
    try:
        git(repo_dir, "worktree", "add", "--detach", str(wt), sha)
        yield wt
    finally:
        subprocess.run(["git", "-C", str(repo_dir), "worktree", "remove", "--force", str(wt)],
                       capture_output=True, text=True)
        shutil.rmtree(tmp, ignore_errors=True)
        subprocess.run(["git", "-C", str(repo_dir), "worktree", "prune"], capture_output=True, text=True)


def run_cmd(cmd: str, cwd: Path, timeout: int) -> dict:
    try:
        p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"exit_code": None, "passed": False, "timed_out": True, "output_tail": ""}
    return {"exit_code": p.returncode, "passed": p.returncode == 0, "timed_out": False,
            "output_tail": (p.stdout + p.stderr)[-2000:]}


def apply_diff(wt: Path, diff: Path, reverse: bool = False) -> str | None:
    """Apply a diff inside a worktree. Returns None on success, else git's message."""
    args = ["git", "-C", str(wt), "apply", "--whitespace=nowarn"] + (["-R"] if reverse else []) + [str(diff.resolve())]
    p = subprocess.run(args, capture_output=True, text=True)
    return None if p.returncode == 0 else (p.stderr.strip() or p.stdout.strip() or "git apply failed")


def select_repo(task_dir: Path, repo_name: str | None) -> tuple[dict, dict, int]:
    """(task meta, the chosen repo entry, number of repos in the task)."""
    meta = load_task(task_dir)
    if meta is None:
        raise ValueError(f"{task_dir}: task.yaml is missing or invalid")
    repos = [r for r in meta.get("repos") or [] if isinstance(r, dict)]
    if repo_name is None:
        if len(repos) != 1:
            raise ValueError("task has several repos; pass --repo")
        return meta, repos[0], len(repos)
    repo = next((r for r in repos if r.get("name") == repo_name), None)
    if repo is None:
        raise ValueError(f"repo '{repo_name}' is not in task.yaml")
    return meta, repo, len(repos)


def hidden_tests(task_dir: Path, repo_name: str) -> tuple[Path, list[Path]]:
    root = task_dir / "hidden-tests" / repo_name
    if not root.is_dir():
        root = task_dir / "hidden-tests"
    return root, ([p for p in root.rglob("*") if p.is_file()] if root.is_dir() else [])


def copy_into(files: list[Path], root: Path, wt: Path) -> None:
    for src in files:
        dst = wt / src.relative_to(root)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def is_test_path(path: str, cfg: dict) -> bool:
    p = PurePosixPath(path)
    if any(part in cfg["test_dirs"] for part in p.parts[:-1]):
        return True
    return any(fnmatch.fnmatch(p.name, g) for g in cfg["test_globs"])


def agent_test_files(repo_dir: Path, base: str, ref: str, cfg: dict) -> list[str]:
    """Test files the agent added or modified between base and ref."""
    names = git(repo_dir, "diff", "--name-only", "--diff-filter=AM", base, ref).splitlines()
    return sorted(n for n in names if n and is_test_path(n, cfg))


def copy_from_ref(repo_dir: Path, ref: str, paths: list[str], wt: Path) -> None:
    for rel in paths:
        p = subprocess.run(["git", "-C", str(repo_dir), "show", f"{ref}:{rel}"], capture_output=True)
        if p.returncode != 0:
            raise ValueError(f"git show {ref}:{rel} failed: {p.stderr.decode(errors='replace').strip()}")
        dst = wt / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(p.stdout)
