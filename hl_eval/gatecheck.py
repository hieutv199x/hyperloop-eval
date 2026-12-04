"""Does the gate catch a known bug?

For each diff in a task's injected-bugs/: start from the correct code
(base_sha + gold.diff), add the tests, apply the bug, run the gate command.
A bug is caught when the gate exits non-zero. No model is called.

The tests are the task's hidden tests by default. With agent_ref they are the
test files the agent wrote at that ref, which measures how many known bugs the
agent's own tests would have caught.
"""
from __future__ import annotations

from pathlib import Path

from . import config as config_mod
from .gitwt import (agent_test_files, apply_diff, copy_from_ref, copy_into, git, hidden_tests, run_cmd,
                    select_repo, worktree)
from .util import now_iso


def gate_check(task_dir: Path, repo_dir: Path, repo_name: str | None = None, gate_cmd: str | None = None,
               agent_ref: str | None = None, timeout: int = 1800, cfg: dict | None = None) -> dict:
    task_dir, repo_dir = Path(task_dir), Path(repo_dir)
    cfg = cfg or config_mod.load()
    meta, repo, _ = select_repo(task_dir, repo_name)
    if not repo_dir.is_dir():
        raise NotADirectoryError(repo_dir)
    base = str(repo["base_sha"])
    cmd = gate_cmd or repo.get("gate_cmd") or repo.get("test_cmd")
    if not cmd:
        raise ValueError("no gate command (pass --gate-cmd, or set gate_cmd or test_cmd in task.yaml)")
    gold = task_dir / "gold.diff"
    if not gold.is_file() or not gold.stat().st_size:
        raise ValueError(f"{gold} is missing or empty")
    bug_root = task_dir / "injected-bugs" / str(repo["name"])
    if not bug_root.is_dir():
        bug_root = task_dir / "injected-bugs"
    bugs = sorted(bug_root.glob("*.diff")) if bug_root.is_dir() else []
    notes: list[str] = []
    if not bugs:
        notes.append("no *.diff files in injected-bugs/")

    result = {"schema": 1, "kind": "gate_check", "task": meta.get("id", task_dir.name), "tier": meta.get("tier"),
              "repo": repo["name"], "gate_cmd": cmd, "tests_from": "hidden-tests", "checked_at": now_iso(),
              "clean": None, "bugs": [], "caught": 0, "total": 0, "notes": notes}

    with worktree(repo_dir, base) as wt:
        err = apply_diff(wt, gold)
        if err:
            raise ValueError(f"gold.diff does not apply at base_sha: {err.splitlines()[0]}")
        if agent_ref:
            head = git(repo_dir, "rev-parse", agent_ref).strip()
            paths = agent_test_files(repo_dir, base, head, cfg)
            result["tests_from"] = f"agent tests at {head[:12]} ({len(paths)} files)"
            if not paths:
                notes.append("the agent ref adds or changes no test files; the gate runs with existing tests only")
            copy_from_ref(repo_dir, head, paths, wt)
        else:
            root, hidden = hidden_tests(task_dir, str(repo["name"]))
            copy_into(hidden, root, wt)

        result["clean"] = run_cmd(cmd, wt, timeout)
        if not result["clean"]["passed"]:
            notes.append("the gate fails on the correct code, so bugs were not run: fix the gate command, "
                         "the tests, or the task first")
            return result

        for bug in bugs:
            entry = {"name": bug.name, "applied": False, "caught": None, "exit_code": None}
            err = apply_diff(wt, bug)
            if err:
                entry["error"] = err.splitlines()[0]
                result["bugs"].append(entry)
                continue
            run = run_cmd(cmd, wt, timeout)
            entry.update(applied=True, caught=not run["passed"], exit_code=run["exit_code"],
                         timed_out=run["timed_out"])
            result["bugs"].append(entry)
            err = apply_diff(wt, bug, reverse=True)
            if err:
                notes.append(f"could not revert {bug.name}; stopped ({err.splitlines()[0]})")
                break

    ran = [b for b in result["bugs"] if b["applied"]]
    result["total"], result["caught"] = len(ran), sum(1 for b in ran if b["caught"])
    if len(ran) < len(bugs):
        notes.append(f"{len(bugs) - len(ran)} bug diff(s) did not apply to the gold state")
    return result
