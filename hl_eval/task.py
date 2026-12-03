"""Golden tasks: scaffold, validate, summarise.

Layout of tasks/<id>/:
  task.yaml  answers.json  gold.diff
  inputs/us.md  inputs/devspec.md      (what the story started from)
  checkpoints/<phase>/   hidden-tests/   injected-bugs/
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import yaml

from . import snapshot as snap

TIERS = ("T0", "T1", "T2")
SURFACES = ("backend", "web", "mobile")
KINDS = ("capability", "regression")
SPLITS = ("dev", "holdout")
SHA_RE = re.compile(r"^[0-9a-f]{7,40}$")
REPLAY_PHASES = ("after-understand", "after-specify", "after-build")


def new_task(tasks_dir: Path, task_id: str, story: str, tier: str, surface: str,
             repos: list[str], kind: str, split: str, rules: list[str]) -> Path:
    root = Path(tasks_dir) / task_id
    if root.exists():
        raise FileExistsError(root)
    parsed = []
    for spec in repos:
        name, sep, sha = spec.partition("@")
        if not sep or not name or not sha:
            raise ValueError(f"--repo must be name@base_sha, got '{spec}'")
        parsed.append({"name": name, "base_sha": sha})
    for sub in ("inputs", "checkpoints", "hidden-tests", "injected-bugs"):
        (root / sub).mkdir(parents=True)
    meta = {"id": task_id, "story": story, "tier": tier, "surface": surface, "repos": parsed,
            "rules": rules, "kind": kind, "split": split}
    (root / "task.yaml").write_text(yaml.safe_dump(meta, sort_keys=False, allow_unicode=True), encoding="utf-8")
    (root / "answers.json").write_text("{}\n", encoding="utf-8")
    (root / "gold.diff").write_text("", encoding="utf-8")
    return root


def load_task(task_dir: Path) -> dict | None:
    try:
        data = yaml.safe_load((Path(task_dir) / "task.yaml").read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return None
    return data if isinstance(data, dict) else None


def validate_task(task_dir: Path) -> list[dict]:
    task_dir = Path(task_dir)
    out: list[dict] = []

    def add(level: str, code: str, message: str) -> None:
        out.append({"level": level, "code": code, "task": task_dir.name, "message": message})

    meta = load_task(task_dir)
    if meta is None:
        add("error", "task-yaml", "task.yaml is missing or not a mapping")
        return out
    if meta.get("id") != task_dir.name:
        add("error", "id-mismatch", f"id '{meta.get('id')}' does not match folder name")
    if not meta.get("story"):
        add("error", "story", "story key is required")
    for key, allowed in (("tier", TIERS), ("surface", SURFACES), ("kind", KINDS), ("split", SPLITS)):
        if meta.get(key) not in allowed:
            add("error", key, f"{key} must be one of {', '.join(allowed)}")
    repos = meta.get("repos")
    if not isinstance(repos, list) or not repos:
        add("error", "repos", "at least one repo with base_sha is required")
    else:
        for r in repos:
            if not isinstance(r, dict) or not r.get("name") or not SHA_RE.match(str(r.get("base_sha", ""))):
                add("error", "base-sha", f"repo entry needs name and a 7-40 char hex base_sha: {r}")
            elif "test_cmd" in r and not isinstance(r["test_cmd"], str):
                add("error", "test-cmd", f"test_cmd must be a string: {r}")

    def filled(rel: str) -> bool:
        p = task_dir / rel
        return p.is_file() and bool(p.read_text(encoding="utf-8", errors="replace").strip())

    cps = [task_dir / "checkpoints" / p for p in REPLAY_PHASES if (task_dir / "checkpoints" / p).is_dir()]
    if not cps and not filled("inputs/us.md"):
        add("error", "no-start", "need inputs/us.md or at least one checkpoint to start a run from")
    if not filled("inputs/devspec.md") and not (task_dir / "checkpoints" / "after-specify").is_dir():
        add("warn", "no-spec", "no inputs/devspec.md or after-specify checkpoint; Build cannot be replayed alone")
    for cp in cps:
        for problem in snap.verify(cp):
            add("error", "checkpoint-integrity", problem)

    try:
        answers = json.loads((task_dir / "answers.json").read_text(encoding="utf-8"))
        if not isinstance(answers, dict):
            add("error", "answers", "answers.json must be an object")
        elif not answers:
            add("warn", "answers-empty", "answers.json is empty; manual gates will have nothing to replay")
    except (OSError, ValueError):
        add("error", "answers", "answers.json is missing or invalid JSON")

    gold = task_dir / "gold.diff"
    if not gold.is_file() or not gold.read_text(encoding="utf-8", errors="replace").strip():
        add("error", "gold-diff", "gold.diff is missing or empty")
    hidden = [p for p in (task_dir / "hidden-tests").rglob("*") if p.is_file()] if (task_dir / "hidden-tests").is_dir() else []
    if not hidden:
        add("error", "hidden-tests", "hidden-tests/ has no files")
    bugs = task_dir / "injected-bugs"
    if not bugs.is_dir() or not any(p.is_file() for p in bugs.rglob("*")):
        add("warn", "injected-bugs", "no injected bugs; this task cannot grade the hard gate")

    # leak check: nothing the agent restores may contain the answers
    hidden_names = {p.name for p in hidden}
    for start in [*cps, task_dir / "inputs"]:
        for p in start.rglob("*"):
            if p.is_file() and (p.name in hidden_names or p.name == "gold.diff"):
                add("error", "leak", f"{p.relative_to(task_dir)} exposes an answer file to the agent")
    return out


def validate_all(tasks_dir: Path) -> dict:
    tasks_dir = Path(tasks_dir)
    dirs = sorted(p for p in tasks_dir.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))) if tasks_dir.is_dir() else []
    findings: list[dict] = []
    counts = {k: Counter() for k in ("tier", "surface", "kind", "split")}
    for d in dirs:
        findings.extend(validate_task(d))
        meta = load_task(d) or {}
        for k in counts:
            counts[k][str(meta.get(k))] += 1
    total = len(dirs)
    holdout = counts["split"].get("holdout", 0)
    if total >= 10 and not 0.2 <= holdout / total <= 0.3:
        findings.append({"level": "warn", "code": "holdout-share", "task": "*",
                         "message": f"holdout is {holdout}/{total}; target is 20-30%"})
    return {"schema": 1, "kind": "task_validation", "total": total,
            "counts": {k: dict(v) for k, v in counts.items()}, "findings": findings,
            "ok": total > 0 and not any(f["level"] == "error" for f in findings)}
