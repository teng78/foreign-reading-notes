"""Unified Windows entrypoint for preparing and rendering foreign reading notes."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.frnlib.article_io import extract_article
from scripts.frnlib.render import render_notes


def _write_analysis_request(article: dict, output_dir: Path, density: str) -> tuple[Path, Path]:
    article_path = output_dir / "article.json"
    request_path = output_dir / "analysis-request.md"
    article_path.write_text(json.dumps(article, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    request_path.write_text(
        "# Codex analysis request\n\n"
        "Read `article.json` and create `analysis.json` that conforms to "
        "`references/analysis-schema.json`. Preserve every original paragraph verbatim. "
        "For each annotation, calculate the exact Unicode `[start, end)` offsets and verify "
        "that `original[start:end] == quote`. Cover vocabulary, collocations, expressions, "
        "grammar or sentence structure, paragraph role, logic, translation, global structure, "
        f"author attitude, and one useful reflection. Requested density: `{density}`.\n",
        encoding="utf-8",
    )
    return article_path, request_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="TXT, Markdown, or DOCX article")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--analysis-json", type=Path)
    parser.add_argument("--density", choices=("light", "balanced", "dense"), default="balanced")
    parser.add_argument("--style", choices=("colorful", "clean", "handwritten"), default="colorful")
    parser.add_argument("--stage", choices=("prepare", "render", "all"), default="all")
    parser.add_argument("--sample-pages", type=int)
    parser.add_argument("--output-name", default="foreign-reading-notes.pdf")
    args = parser.parse_args(argv)

    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    article = extract_article(args.input)

    if args.stage in {"prepare", "all"}:
        article_path, request_path = _write_analysis_request(article, output_dir, args.density)
        print(f"Prepared extracted article: {article_path}")
        print(f"Prepared Codex analysis instructions: {request_path}")
        if args.stage == "prepare":
            return 0

    analysis_path = args.analysis_json
    if analysis_path is None:
        candidate = output_dir / "analysis.json"
        if candidate.is_file():
            analysis_path = candidate
        else:
            print(
                "Analysis is required before rendering. In a Codex run, create analysis.json "
                "from analysis-request.md with the current model, then rerun with --analysis-json.",
                file=sys.stderr,
            )
            return 3

    pdf = render_notes(
        analysis_path=analysis_path,
        output_dir=output_dir,
        density=args.density,
        style=args.style,
        sample_pages=args.sample_pages,
        project_root=PROJECT_ROOT,
        expected_paragraphs=article["paragraphs"],
        output_name=args.output_name,
    )
    print(f"Rendered PDF: {pdf}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
