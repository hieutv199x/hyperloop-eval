"""Every assumption about HyperLoop's on-disk formats lives here.

The defaults were written without access to the HyperLoop source. Override any
of them in `hl-eval.config.json` (same shape, partial is fine) instead of
editing code.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

CONFIG_FILE = "hl-eval.config.json"

DEFAULTS: dict = {
    # Global temp area: `collect PROJ-1` resolves to <us_ready_root>/PROJ-1 when
    # the argument is not itself a directory. Use "proj/PROJ-1" for per-project keys.
    "us_ready_root": "~/.us-ready",
    # Marker files live in <story_dir>/<track_dir>/; a phase is done when any
    # of its markers exists. ASSUMED names: at-aligned, at-code-done,
    # at-review-pass. The others appear in the HyperLoop flow doc.
    "track_dir": ".track",
    "phase_markers": {
        "understand": ["at-aligned"],
        "specify": ["at-devspec-approved"],
        "build": ["at-code-done"],
        "verify": ["at-review-pass", "at-ui-pass-web"],
        "handoff": ["at-delivered", "at-mr-created", "at-committed"],
    },
    # File names searched anywhere under the story dir (shallowest match wins).
    "files": {
        "complexity": "complexity.json",
        "verdict": "story-verdict.json",
        "story": "story.json",
        "review": "review.json",          # ASSUMED name
        "plan": "plan.json",
        "skill_log": "skills-loaded.jsonl",  # ASSUMED name and format
    },
    # Dotted paths inside those files.
    "fields": {
        "tier": "tier",                    # complexity.json
        "verdict": "verdict",              # story-verdict.json
        "attempts": "attempts",            # story-verdict.json, ASSUMED
        "degraded": "degraded",            # story-verdict.json, ASSUMED
        "failure_class": "failure_class",  # story.json
        "must_fix": "must_fix",            # review.json: int or list of {rule}
        "expected_skills": "skills",       # plan.json: list of str or {name}
    },
    "pass_verdicts": ["PASS"],
    "snapshot_exclude": ["repos", "node_modules", "target", "build", ".git"],
    # What counts as a test file when looking at the agent's diff.
    "test_dirs": ["test", "tests", "__tests__"],
    "test_globs": ["*Test.java", "*Tests.java", "*IT.java", "*Test.kt", "*.spec.ts", "*.spec.js",
                   "*.test.ts", "*.test.tsx", "*.test.js", "test_*.py", "*_test.py", "*_test.go",
                   "*Test.cs", "*Tests.cs"],
    # Which phases to re-run when a pack file changes. First match wins. A skill
    # file that matches nothing is treated as a platform skill (stage_default).
    "stage_map": [
        ["*implement/references/planning.md", ["specify"]],
        ["*implement/references/building.md", ["build"]],
        ["*implement/*", ["specify", "build"]],
        ["*generate-devspec/*", ["specify"]],
        ["*grill-me/*", ["understand"]],
        ["*tdd/*", ["build"]],
        ["*verify-before-claim/*", ["build"]],
        ["*code-review/*", ["verify"]],
        ["*receive-review/*", ["verify"]],
        ["*diagnose-failure/*", ["verify"]],
        ["*delegate/references/test-gen-brief.md", ["build"]],
        ["*delegate/*", ["understand", "build"]],
        ["*handoff/*", ["build"]],
        ["*write-mr/*", ["handoff"]],
        ["*retro/*", ["handoff"]],
        ["*write-skill/*", []],
        ["*steering/core.md", ["understand", "specify", "build", "verify", "handoff"]],
        ["*steering/chain-triage.md", ["understand"]],
        ["*steering/chain-align.md", ["understand"]],
        ["*steering/chain-devspec-gitprep.md", ["specify"]],
        ["*steering/chain-run.md", ["build"]],
        ["*steering/chain-code-test.md", ["build"]],
        ["*steering/chain-review.md", ["verify", "handoff"]],
        ["*steering/chain-lite.md", ["specify", "build", "verify"]],
    ],
    "stage_default": ["build"],
    "lint": {
        "skill_file": "SKILL.md",
        "steering_dir": "steering",
        "max_steering_chars": 28000,
        "warn_skill_chars": 28000,
        "rule_id_pattern": r"\b(?:GP|PF)-[A-Z0-9]+(?:-[A-Z0-9]+)*\b",
        "lock_file": "skills.lock.json",
    },
}


def _merge(base: dict, over: dict) -> dict:
    for key, value in over.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _merge(base[key], value)
        else:
            base[key] = value
    return base


def load(path: str | Path | None = None) -> dict:
    cfg = copy.deepcopy(DEFAULTS)
    p = Path(path) if path else Path.cwd() / CONFIG_FILE
    if p.is_file():
        _merge(cfg, json.loads(p.read_text(encoding="utf-8")))
    elif path:
        raise FileNotFoundError(f"config not found: {p}")
    return cfg
