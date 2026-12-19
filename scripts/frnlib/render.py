"""Prepare Typst inputs and compile a foreign-reading-notes PDF."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

from .analysis import validate_analysis
from .layout import build_layout
from .signature import read_signature


def find_typst() -> Path:
    """Locate Typst from PATH or the standard WinGet package directory."""
    command = shutil.which("typst")
    if command:
        return Path(command).resolve()
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        candidates = sorted(
            Path(local_app_data).glob(
                "Microsoft/WinGet/Packages/Typst.Typst_*/typst-*-pc-windows-msvc/typst.exe"
            )
        )
        if candidates:
            return candidates[-1].resolve()
    raise FileNotFoundError(
        "Typst was not found. Install Typst >=0.14.0 with: winget install --id Typst.Typst --exact"
    )


def _write_json(path: Path, data: dict) -> None:
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
    )


def render_notes(
    *,
    analysis_path: Path,
    output_dir: Path,
    density: str,
    style: str,
    sample_pages: int | None,
    project_root: Path,
    expected_paragraphs: list[str] | None = None,
    output_name: str = "foreign-reading-notes.pdf",
) -> Path:
    """Validate analysis, build a layout plan, and compile it through Typst."""
    project_root = project_root.resolve()
    analysis_path = analysis_path.resolve()
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    analysis = json.loads(analysis_path.read_text(encoding="utf-8"))
    validate_analysis(analysis, expected_paragraphs=expected_paragraphs)
    layout = build_layout(analysis, density, style, sample_pages)
    layout["signature"] = read_signature(project_root)

    copied_analysis = output_dir / "analysis.json"
    layout_path = output_dir / "layout.json"
    main_typ = output_dir / "foreign-reading-notes.typ"
    extension_typ = output_dir / "extensions.typ"
    _write_json(copied_analysis, analysis)
    _write_json(layout_path, layout)
    shutil.copy2(project_root / "templates" / "foreign-reading-notes.typ", main_typ)
    shutil.copy2(project_root / "templates" / "extensions.typ", extension_typ)

    typst = find_typst()
    cache_dir = project_root / ".typst-cache" / "packages"
    cache_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = output_dir / output_name
    log_path = output_dir / "typst.log"
    env = os.environ.copy()
    env["TYPST_PACKAGE_CACHE_PATH"] = str(cache_dir)
    env.setdefault("SOURCE_DATE_EPOCH", "0")
    command = [
        str(typst),
        "compile",
        str(main_typ),
        str(pdf_path),
        "--root",
        str(output_dir),
        "--input",
        "data=layout.json",
    ]
    if sample_pages is not None:
        command.extend(["--pages", f"1-{sample_pages}"])
    result = subprocess.run(
        command,
        cwd=output_dir,
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
    )
    log_path.write_text(
        "$ " + subprocess.list2cmdline(command) + "\n\n" + result.stdout + result.stderr,
        encoding="utf-8",
    )
    if result.returncode != 0:
        raise RuntimeError(f"Typst compilation failed; see {log_path}\n{result.stderr}")
    if not pdf_path.is_file() or pdf_path.stat().st_size == 0:
        raise RuntimeError("Typst reported success but did not produce a PDF")
    (output_dir / "render.sha256").write_text(
        hashlib.sha256(pdf_path.read_bytes()).hexdigest() + "  " + pdf_path.name + "\n",
        encoding="utf-8",
    )
    return pdf_path
