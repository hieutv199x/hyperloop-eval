"""Score an agent's committed work against a golden task.

Two deterministic checks, both on a throwaway git worktree so the user's
checkout is never touched:
  1. hidden tests: copied in, then the repo's test command is run;
  2. files: what changed since base_sha versus the files in gold.diff.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from .task import load_task
from .util import now_iso

_DIFF_GIT = re.compile(r"^diff --git a/.+? b/(.+)$")
_PLUS = re.compile(r"^\+\+\+ b/(.+)$")


def gold_files(diff_text: str) -> list[str]:
    files: set[str] = set()
    for line in diff_text.splitlines():
        m = _DIFF_GIT.match(line) or _PLUS.match(line)
        if m:
            files.add(m.group(1).strip())
    return sorted(files)


def _git(repo: Path, *args: str) -> str:
    p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if p.returncode != 0:
        raise ValueError(f"git {' '.join(args)} failed: {p.stderr.strip() or p.stdout.strip()}")
    return p.stdout


def grade(task_dir: Path, repo_dir: Path, repo_name: str | None = None, ref: str = "HEAD",
          test_cmd: str | None = None, timeout: int = 1800, trial: int = 1) -> dict:
    task_dir, repo_dir = Path(task_dir), Path(repo_dir)
    meta = load_task(task_dir)
    if meta is None:
        raise ValueError(f"{task_dir}: task.yaml is missing or invalid")
    repos = [r for r in meta.get("repos") or [] if isinstance(r, dict)]
    if repo_name is None:
        if len(repos) != 1:
            raise ValueError("task has several repos; pass --repo")
        repo = repos[0]
    else:
        repo = next((r for r in repos if r.get("name") == repo_name), None)
        if repo is None:
            raise ValueError(f"repo '{repo_name}' is not in task.yaml")
    if not repo_dir.is_dir():
        raise NotADirectoryError(repo_dir)
    base = str(repo["base_sha"])
    notes: list[str] = []

    head = _git(repo_dir, "rev-parse", ref).strip()
    if _git(repo_dir, "status", "--porcelain").strip():
        notes.append("working tree has uncommitted changes; only committed work at the graded ref is scored")
    changed = sorted(f for f in _git(repo_dir, "diff", "--name-only", base, head).splitlines() if f)

    gold_path = task_dir / "gold.diff"
    gold = gold_files(gold_path.read_text(encoding="utf-8", errors="replace")) if gold_path.is_file() else []
    if len(repos) > 1:
        notes.append("gold.diff covers every repo of the task; 'missing' may list files of other repos")
    missing, extra = sorted(set(gold) - set(changed)), sorted(set(changed) - set(gold))
    files = {"gold": gold, "changed": changed, "missing": missing, "extra": extra,
             "recall": round((len(gold) - len(missing)) / len(gold), 3) if gold else None}

    hidden_root = task_dir / "hidden-tests" / str(repo["name"])
    if not hidden_root.is_dir():
        hidden_root = task_dir / "hidden-tests"
    hidden = [p for p in hidden_root.rglob("*") if p.is_file()] if hidden_root.is_dir() else []
    cmd = test_cmd or repo.get("test_cmd")
    tests = {"copied": len(hidden), "cmd": cmd, "exit_code": None, "passed": None,
             "timed_out": False, "output_tail": ""}
    if not hidden:
        notes.append("no hidden tests found; tests not run")
    elif not cmd:
        notes.append("no test command (set test_cmd in task.yaml or pass --test-cmd); tests not run")
    else:
        tmp = Path(tempfile.mkdtemp(prefix="hl-eval-"))
        wt = tmp / "wt"
        try:
            _git(repo_dir, "worktree", "add", "--detach", str(wt), head)
            for src in hidden:
                dst = wt / src.relative_to(hidden_root)
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
            try:
                p = subprocess.run(cmd, shell=True, cwd=wt, capture_output=True, text=True, timeout=timeout)
                tests.update(exit_code=p.returncode, passed=p.returncode == 0,
                             output_tail=(p.stdout + p.stderr)[-2000:])
            except subprocess.TimeoutExpired:
                tests.update(passed=False, timed_out=True)
        finally:
            subprocess.run(["git", "-C", str(repo_dir), "worktree", "remove", "--force", str(wt)],
                           capture_output=True, text=True)
            shutil.rmtree(tmp, ignore_errors=True)

    return {"schema": 1, "kind": "graded_run", "task": meta.get("id", task_dir.name), "story": meta.get("story"),
            "tier": meta.get("tier"), "repo": repo["name"], "trial": trial, "base_sha": base, "graded_sha": head,
            "graded_at": now_iso(), "hidden_tests": tests, "files": files, "notes": notes}
