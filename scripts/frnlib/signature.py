"""Keep personal footer text outside the shared project files."""

from pathlib import Path


def read_signature(project_root: Path) -> str:
    path = project_root / "signature.local.txt"
    if not path.exists():
        return "Foreign Reading Notes"
    value = path.read_text(encoding="utf-8-sig").strip()
    if not value or len(value.splitlines()) != 1:
        raise ValueError("signature.local.txt must contain one non-empty line")
    return value
