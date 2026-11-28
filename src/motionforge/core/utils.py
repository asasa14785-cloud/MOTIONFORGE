from __future__ import annotations
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Sequence


def run_checked(args: Sequence[str], *, cwd: str | Path | None = None, timeout: int = 1800) -> subprocess.CompletedProcess[str]:
    """Run an executable without a shell; arguments must be passed separately."""
    if not args:
        raise ValueError("Empty command")
    return subprocess.run(
        [str(x) for x in args], cwd=str(cwd) if cwd else None,
        text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        check=True, timeout=timeout,
    )


def which(name: str) -> str | None:
    return shutil.which(name)


def sha256_file(path: str | Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def stable_hash(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def write_json(path: str | Path, value: Any) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def read_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def ensure_inside(path: str | Path, root: str | Path) -> Path:
    resolved = Path(path).expanduser().resolve()
    root_resolved = Path(root).expanduser().resolve()
    if resolved != root_resolved and root_resolved not in resolved.parents:
        raise ValueError(f"Path escapes project root: {resolved}")
    return resolved
