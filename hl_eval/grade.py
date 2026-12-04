"""Score an agent's committed work against a golden task.

Deterministic checks, all on throwaway git worktrees so the user's checkout
is never touched:
  1. hidden tests: copied in, then the repo's test command is run;
  2. files: what changed since base_sha versus the files in gold.diff;
  3. optionally, the agent's own tests: red on base, green on the gold code.
"""
from __future__ import annotations

import re
from pathlib import Path

from . import config as config_mod
from .gitwt import (agent_test_files, apply_diff, copy_from_ref, copy_into, git, hidden_tests, run_cmd,
                    select_repo, worktree)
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


def grade(task_dir: Path, repo_dir: Path, repo_name: str | None = None, ref: str = "HEAD",
          test_cmd: str | None = None, timeout: int = 1800, trial: int = 1,
          agent_tests: bool = False, cfg: dict | None = None) -> dict:
    task_dir, repo_dir = Path(task_dir), Path(repo_dir)
    cfg = cfg or config_mod.load()
    meta, repo, n_repos = select_repo(task_dir, repo_name)
    if not repo_dir.is_dir():
        raise NotADirectoryError(repo_dir)
    base = str(repo["base_sha"])
    notes: list[str] = []

    head = git(repo_dir, "rev-parse", ref).strip()
    if git(repo_dir, "status", "--porcelain").strip():
        notes.append("working tree has uncommitted changes; only committed work at the graded ref is scored")
    changed = sorted(f for f in git(repo_dir, "diff", "--name-only", base, head).splitlines() if f)

    gold_path = task_dir / "gold.diff"
    gold = gold_files(gold_path.read_text(encoding="utf-8", errors="replace")) if gold_path.is_file() else []
    if n_repos > 1:
        notes.append("gold.diff covers every repo of the task; 'missing' may list files of other repos")
    missing, extra = sorted(set(gold) - set(changed)), sorted(set(changed) - set(gold))
    files = {"gold": gold, "changed": changed, "missing": missing, "extra": extra,
             "recall": round((len(gold) - len(missing)) / len(gold), 3) if gold else None}

    hidden_root, hidden = hidden_tests(task_dir, str(repo["name"]))
    cmd = test_cmd or repo.get("test_cmd")
    tests = {"copied": len(hidden), "cmd": cmd, "exit_code": None, "passed": None,
             "timed_out": False, "output_tail": ""}
    if not hidden:
        notes.append("no hidden tests found; tests not run")
    elif not cmd:
        notes.append("no test command (set test_cmd in task.yaml or pass --test-cmd); tests not run")
    else:
        with worktree(repo_dir, head) as wt:
            copy_into(hidden, hidden_root, wt)
            tests.update(run_cmd(cmd, wt, timeout))

    result = {"schema": 1, "kind": "graded_run", "task": meta.get("id", task_dir.name), "story": meta.get("story"),
              "tier": meta.get("tier"), "repo": repo["name"], "trial": trial, "base_sha": base, "graded_sha": head,
              "graded_at": now_iso(), "hidden_tests": tests, "files": files, "notes": notes}
    if agent_tests:
        result["agent_tests"] = grade_agent_tests(repo_dir, base, head, gold_path, cmd, timeout, cfg, notes)
    return result


def grade_agent_tests(repo_dir: Path, base: str, head: str, gold_path: Path, cmd: str | None,
                      timeout: int, cfg: dict, notes: list[str]) -> dict:
    """Do the agent's own tests mean anything?

    on_base: its tests on the code before the change. They must fail, or they
    do not test the change. on_gold: its tests on the reference implementation.
    They must pass, or they are tied to the agent's own implementation.
    """
    paths = agent_test_files(repo_dir, base, head, cfg)
    out = {"files": paths, "on_base": None, "on_gold": None, "verdict": "none"}
    if not paths:
        notes.append("agent added or changed no test files (see test_globs, test_dirs in config)")
        return out
    if not cmd:
        out["verdict"] = "not-run"
        return out
    with worktree(repo_dir, base) as wt:
        copy_from_ref(repo_dir, head, paths, wt)
        out["on_base"] = run_cmd(cmd, wt, timeout)
    if gold_path.is_file() and gold_path.stat().st_size:
        with worktree(repo_dir, base) as wt:
            err = apply_diff(wt, gold_path)
            if err:
                notes.append(f"gold.diff does not apply at base_sha, agent tests not run on gold: {err.splitlines()[0]}")
            else:
                copy_from_ref(repo_dir, head, paths, wt)
                out["on_gold"] = run_cmd(cmd, wt, timeout)
    if out["on_base"]["passed"]:
        out["verdict"] = "vacuous"
    elif out["on_gold"] is None:
        out["verdict"] = "red-only"
    elif not out["on_gold"]["passed"]:
        out["verdict"] = "coupled"
    else:
        out["verdict"] = "ok"
    return out
