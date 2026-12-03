"""Copy a story's .us-ready dir at a phase boundary, with a hash manifest."""
from __future__ import annotations

import shutil
from pathlib import Path

from .util import now_iso, read_json, sha256_file, write_json

PHASES = ("after-understand", "after-specify", "after-build", "after-verify")
MANIFEST = "manifest.json"


def snapshot(story_dir: Path, phase: str, out_dir: Path, cfg: dict, force: bool = False) -> Path:
    story_dir, out_dir = Path(story_dir), Path(out_dir)
    if phase not in PHASES:
        raise ValueError(f"phase must be one of {', '.join(PHASES)}")
    if not story_dir.is_dir():
        raise NotADirectoryError(story_dir)
    dest = out_dir / phase
    if dest.exists():
        if not force:
            raise FileExistsError(f"{dest} exists (use --force to replace)")
        shutil.rmtree(dest)
    shutil.copytree(story_dir, dest, ignore=shutil.ignore_patterns(*cfg["snapshot_exclude"]))
    files = {str(p.relative_to(dest)): sha256_file(p) for p in sorted(dest.rglob("*")) if p.is_file()}
    write_json(dest / MANIFEST, {"schema": 1, "story": story_dir.name, "phase": phase,
                                 "created_at": now_iso(), "files": files})
    return dest


def verify(checkpoint: Path) -> list[str]:
    """Problems found comparing a checkpoint with its manifest (empty = intact)."""
    manifest = read_json(checkpoint / MANIFEST)
    if not isinstance(manifest, dict) or "files" not in manifest:
        return [f"{checkpoint}: missing or unreadable {MANIFEST}"]
    problems = []
    for rel, digest in manifest["files"].items():
        p = checkpoint / rel
        if not p.is_file():
            problems.append(f"{checkpoint}: {rel} is missing")
        elif sha256_file(p) != digest:
            problems.append(f"{checkpoint}: {rel} changed since snapshot")
    return problems
