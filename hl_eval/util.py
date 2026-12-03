from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def mtime_iso(path: Path) -> str:
    return datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(timespec="seconds")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_story(arg: str, cfg: dict) -> Path:
    """A story dir given as a path, or as a key under the global .us-ready root."""
    direct = Path(arg).expanduser()
    if direct.is_dir():
        return direct
    under_root = Path(cfg["us_ready_root"]).expanduser() / arg
    if under_root.is_dir():
        return under_root
    raise NotADirectoryError(f"{arg}: not a directory, and not found under {cfg['us_ready_root']}")


def find_file(root: Path, name: str) -> Path | None:
    """Shallowest file called `name` under root, or None."""
    matches = [p for p in root.rglob(name) if p.is_file()]
    return min(matches, key=lambda p: (len(p.parts), str(p))) if matches else None


def read_json(path: Path | None) -> Any:
    if path is None:
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def dig(data: Any, dotted: str) -> Any:
    for key in dotted.split("."):
        if not isinstance(data, dict) or key not in data:
            return None
        data = data[key]
    return data


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
