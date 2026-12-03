"""Step A: passive metrics from a finished (or running) story's .us-ready dir.

Never fails on a missing source: the field becomes null and the source is
listed in `missing_sources`, so a wrong format assumption is visible.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from .util import dig, find_file, mtime_iso, now_iso, read_json


def _names(items) -> list[str]:
    out = []
    for it in items or []:
        if isinstance(it, str):
            out.append(it)
        elif isinstance(it, dict):
            name = it.get("name") or it.get("skill")
            if name:
                out.append(str(name))
    return out


def _read_skill_log(path: Path | None) -> list[str] | None:
    if path is None:
        return None
    loaded: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entry = json.loads(line)
        except ValueError:
            entry = line  # plain skill name per line
        loaded.extend(_names([entry]))
    return sorted(set(loaded))


def collect(story_dir: Path, cfg: dict) -> dict:
    story_dir = Path(story_dir)
    if not story_dir.is_dir():
        raise NotADirectoryError(story_dir)
    files, fields = cfg["files"], cfg["fields"]
    missing: list[str] = []

    def load(key: str):
        path = find_file(story_dir, files[key])
        if path is None:
            missing.append(files[key])
        return path

    # markers and phases
    track = story_dir / cfg["track_dir"]
    markers = {p.name: mtime_iso(p) for p in sorted(track.iterdir()) if p.is_file()} if track.is_dir() else {}
    if not track.is_dir():
        missing.append(cfg["track_dir"] + "/")
    phases = {}
    for phase, names in cfg["phase_markers"].items():
        hit = [n for n in names if n in markers]
        phases[phase] = {"done": bool(hit), "at": min(markers[n] for n in hit) if hit else None, "markers": hit}

    tier = dig(read_json(load("complexity")), fields["tier"])

    verdict_doc = read_json(load("verdict"))
    verdict = dig(verdict_doc, fields["verdict"])
    attempts = dig(verdict_doc, fields["attempts"])
    degraded = dig(verdict_doc, fields["degraded"])
    passed = verdict in cfg["pass_verdicts"] if verdict is not None else None
    first_pass = (passed and attempts == 1) if isinstance(attempts, int) and passed is not None else None

    failure_class = dig(read_json(load("story")), fields["failure_class"])

    must_fix_raw = dig(read_json(load("review")), fields["must_fix"])
    if isinstance(must_fix_raw, list):
        must_fix = len(must_fix_raw)
        by_rule = dict(Counter(str(i.get("rule", "unknown")) if isinstance(i, dict) else "unknown" for i in must_fix_raw))
    elif isinstance(must_fix_raw, int):
        must_fix, by_rule = must_fix_raw, {}
    else:
        must_fix, by_rule = None, {}

    expected = sorted(set(_names(dig(read_json(load("plan")), fields["expected_skills"]))))
    loaded = _read_skill_log(load("skill_log"))
    skills_missing = sorted(set(expected) - set(loaded)) if loaded is not None else None

    return {
        "schema": 1,
        "kind": "live_story",
        "story": story_dir.name,
        "collected_at": now_iso(),
        "tier": tier,
        "phases": phases,
        "markers": markers,
        "gate": {"verdict": verdict, "passed": passed, "attempts": attempts,
                 "first_pass": first_pass, "failure_class": failure_class},
        "review": {"must_fix": must_fix, "by_rule": by_rule},
        "skills": {"expected": expected, "loaded": loaded, "missing": skills_missing},
        "degraded": degraded,
        "missing_sources": missing,
    }
