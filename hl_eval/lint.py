"""Step B (L0): static checks on a context pack (skills + steering).

Covered: size limits, duplicate skill names, hash drift against a lock file,
rule-id inventory. Not covered yet: contradictory rules, platform detector.
"""
from __future__ import annotations

import re
from pathlib import Path

from .util import read_json, sha256_file, write_json


def _finding(level: str, code: str, path: Path | str, message: str) -> dict:
    return {"level": level, "code": code, "path": str(path), "message": message}


def lint(assets_dir: Path, cfg: dict, write_lock: bool = False) -> dict:
    assets_dir = Path(assets_dir)
    if not assets_dir.is_dir():
        raise NotADirectoryError(assets_dir)
    lc = cfg["lint"]
    findings: list[dict] = []

    skills: dict[str, Path] = {}
    for path in sorted(assets_dir.rglob(lc["skill_file"])):
        name = path.parent.name
        if name in skills:
            findings.append(_finding("error", "duplicate-skill", path, f"skill '{name}' also at {skills[name]}"))
            continue
        skills[name] = path
    steering = sorted(p for p in assets_dir.rglob("*.md") if lc["steering_dir"] in p.relative_to(assets_dir).parts[:-1])
    if not skills and not steering:
        findings.append(_finding("error", "empty-pack", assets_dir, "no skills or steering files found"))

    rule_re = re.compile(lc["rule_id_pattern"])
    rules: dict[str, list[str]] = {}
    sizes: dict[str, int] = {}
    for path in [*skills.values(), *steering]:
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = str(path.relative_to(assets_dir))
        sizes[rel] = len(text)
        for rid in sorted(set(rule_re.findall(text))):
            rules.setdefault(rid, []).append(rel)
    for path in steering:
        n = sizes[str(path.relative_to(assets_dir))]
        if n > lc["max_steering_chars"]:
            findings.append(_finding("error", "steering-too-large", path, f"{n} chars > {lc['max_steering_chars']}"))
    for path in skills.values():
        n = sizes[str(path.relative_to(assets_dir))]
        if n > lc["warn_skill_chars"]:
            findings.append(_finding("warn", "skill-large", path, f"{n} chars > {lc['warn_skill_chars']}"))

    hashes = {name: sha256_file(path) for name, path in skills.items()}
    lock_path = assets_dir / lc["lock_file"]
    if write_lock:
        write_json(lock_path, hashes)
    else:
        lock = read_json(lock_path) if lock_path.is_file() else None
        if lock is None:
            findings.append(_finding("warn", "no-lock", lock_path, "no lock file; run with --write-lock to pin skill hashes"))
        else:
            for name in sorted(set(lock) | set(hashes)):
                if name not in hashes:
                    findings.append(_finding("error", "skill-missing", lock_path, f"'{name}' is pinned but not in the pack"))
                elif name not in lock:
                    findings.append(_finding("error", "skill-unpinned", skills[name], f"'{name}' is not in the lock file"))
                elif lock[name] != hashes[name]:
                    findings.append(_finding("error", "skill-drift", skills[name], f"'{name}' differs from its pinned hash"))

    return {
        "schema": 1,
        "kind": "context_lint",
        "assets_dir": str(assets_dir),
        "skills": hashes,
        "sizes": sizes,
        "rules": rules,
        "findings": findings,
        "ok": not any(f["level"] == "error" for f in findings),
    }
