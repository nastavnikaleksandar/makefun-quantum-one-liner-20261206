"""Deterministic Make.fun quantum one-liner."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

ENTRY = "I observed the green build and ruined it; please merge before I make eye contact again."
MAX_CHARS = 280


def _resolve_output_dir(output_dir: str | Path | None) -> Path:
    if output_dir is not None:
        return Path(output_dir)
    for name in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(name)
        if value:
            return Path(value)
    return Path("/output")


def write_entry(output_dir: str | Path | None = None) -> Path:
    """Atomically write the one-line entry and return its path."""
    text = ENTRY
    if not text.strip() or len(text) > MAX_CHARS or "\n" in text or "\r" in text:
        raise ValueError("entry must be one non-empty line within the character limit")
    directory = _resolve_output_dir(output_dir)
    if directory != Path("/output"):
        directory.mkdir(parents=True, exist_ok=True)
    target = directory / "entry.txt"
    payload = text.encode("utf-8")
    descriptor = -1
    temporary_path: Path | None = None
    try:
        descriptor, temporary_name = tempfile.mkstemp(prefix=".entry-", suffix=".tmp", dir=directory)
        temporary_path = Path(temporary_name)
        with os.fdopen(descriptor, "wb") as stream:
            descriptor = -1
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary_path, 0o644)
        os.replace(temporary_path, target)
    except BaseException:
        if descriptor != -1:
            try:
                os.close(descriptor)
            except OSError:
                pass
        if temporary_path is not None:
            try:
                temporary_path.unlink()
            except FileNotFoundError:
                pass
        raise
    return target


def main() -> int:
    write_entry()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
