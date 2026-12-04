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


def restore(checkpoint: Path, story_dir: Path, safe_root: Path, force: bool = False) -> Path:
    """Copy a checkpoint back into a story dir so a phase can be re-run from it.

    An existing story dir is replaced only with force, and only when it lives
    under safe_root (the global .us-ready root): this never deletes a directory
    somewhere else on disk.
    """
    checkpoint, story_dir = Path(checkpoint), Path(story_dir).expanduser()
    if not checkpoint.is_dir():
        raise NotADirectoryError(f"{checkpoint}: no such checkpoint")
    problems = verify(checkpoint)
    if problems:
        raise ValueError("checkpoint is not intact: " + "; ".join(problems[:3]))
    if story_dir.exists() and any(story_dir.iterdir()):
        if not force:
            raise FileExistsError(f"{story_dir} exists and is not empty (use --force to replace it)")
        root = Path(safe_root).expanduser().resolve()
        if root not in story_dir.resolve().parents:
            raise ValueError(f"refusing to replace {story_dir}: it is not under {root}")
        shutil.rmtree(story_dir)
    shutil.copytree(checkpoint, story_dir, ignore=shutil.ignore_patterns(MANIFEST), dirs_exist_ok=True)
    return story_dir
