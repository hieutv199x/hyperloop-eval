"""Which phases to re-run, and on which tasks, when pack files change.

The point is to avoid a full-chain run: a change to one skill needs only the
phase that loads it, started from the checkpoint before that phase.
"""
from __future__ import annotations

import fnmatch
from pathlib import Path, PurePosixPath

ORDER = ("understand", "specify", "build", "verify", "handoff")

PHASES = {
    "understand": {"start": "empty story dir, inputs/us.md as the brief",
                   "grader": "manual (docs/stage-eval.md)", "auto": False},
    "specify": {"start": "checkpoint after-understand",
                "grader": "manual (docs/stage-eval.md)", "auto": False},
    "build": {"start": "checkpoint after-specify, or inputs/devspec.md as the brief",
              "grader": "hl-eval grade --agent-tests", "auto": True},
    "verify": {"start": "gold state plus each diff in injected-bugs/ (no agent run for the script gate)",
               "grader": "hl-eval gate-check", "auto": True},
    "handoff": {"start": "checkpoint after-verify",
                "grader": "manual", "auto": False},
}


def _phases_for(path: str, cfg: dict) -> tuple[list[str], str]:
    posix = PurePosixPath(path).as_posix()
    for pattern, phases in cfg["stage_map"]:
        if fnmatch.fnmatch(posix, pattern):
            return list(phases), pattern
    parts = PurePosixPath(posix).parts
    if posix.endswith(".md") and ("skills" in parts or PurePosixPath(posix).name == "SKILL.md"):
        return list(cfg["stage_default"]), "unmapped skill file, treated as a platform skill"
    return [], "not a pack file"


def _ready(task_dir: Path, phase: str) -> bool:
    def filled(rel: str) -> bool:
        p = task_dir / rel
        return p.is_file() and p.stat().st_size > 0

    cp = task_dir / "checkpoints"
    if phase == "understand":
        return filled("inputs/us.md")
    if phase == "specify":
        return (cp / "after-understand").is_dir()
    if phase == "build":
        return (cp / "after-specify").is_dir() or filled("inputs/devspec.md")
    if phase == "verify":
        bugs = task_dir / "injected-bugs"
        return filled("gold.diff") and bugs.is_dir() and any(bugs.glob("*.diff"))
    return (cp / "after-verify").is_dir()


def affected(files: list[str], cfg: dict, tasks_dir: Path | None = None) -> dict:
    per_file = []
    phases: set[str] = set()
    for f in files:
        ph, why = _phases_for(f, cfg)
        per_file.append({"file": f, "phases": ph, "matched": why})
        phases.update(ph)
    task_dirs = sorted(p for p in Path(tasks_dir).iterdir() if (p / "task.yaml").is_file()) \
        if tasks_dir and Path(tasks_dir).is_dir() else []
    plan = []
    for name in ORDER:
        if name not in phases:
            continue
        ready = [t.name for t in task_dirs if _ready(t, name)]
        plan.append({"phase": name, **PHASES[name], "tasks_ready": ready,
                     "tasks_not_ready": [t.name for t in task_dirs if t.name not in ready]})
    return {"schema": 1, "kind": "affected", "files": per_file, "plan": plan,
            "full_chain_needed": phases >= set(ORDER)}


def render(result: dict) -> str:
    lines = []
    for f in result["files"]:
        lines.append(f"{f['file']}: {', '.join(f['phases']) or 'no phase'}  [{f['matched']}]")
    if not result["plan"]:
        return "\n".join(lines + ["", "Nothing to re-run."]) + "\n"
    lines.append("")
    for step in result["plan"]:
        lines += [f"Re-run phase: {step['phase']}",
                  f"  start from: {step['start']}",
                  f"  grade with: {step['grader']}",
                  f"  tasks ready: {', '.join(step['tasks_ready']) or 'none'}"]
        if step["tasks_not_ready"]:
            lines.append(f"  tasks missing what this phase needs: {', '.join(step['tasks_not_ready'])}")
    if result["full_chain_needed"]:
        lines.append("\nEvery phase is affected: this change needs a full-chain run.")
    return "\n".join(lines) + "\n"
