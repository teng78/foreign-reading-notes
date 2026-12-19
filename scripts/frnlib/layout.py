"""Turn validated analysis into a deterministic, naturally paginated flow."""

from __future__ import annotations

import copy

from .analysis import validate_analysis


DENSITIES = {"light", "balanced", "dense"}
STYLES = {"colorful", "clean", "handwritten"}


def _add_typst_offsets(paragraph: dict) -> None:
    """Add UTF-8 byte offsets used only by Typst's string slicing API.

    The analysis contract deliberately uses Unicode code-point offsets.  Typst's
    ``str.slice`` accepts UTF-8 byte positions instead, so keep the canonical
    offsets intact and add render-only companions on the copied layout item.
    """
    original = paragraph["original"]
    for annotation in paragraph["annotations"]:
        annotation["typst_start"] = len(original[: annotation["start"]].encode("utf-8"))
        annotation["typst_end"] = len(original[: annotation["end"]].encode("utf-8"))


def _page_summary(paragraphs: list[dict]) -> dict:
    return {
        "main_idea": " / ".join(p["main_idea"] for p in paragraphs),
        "roles": " -> ".join(p["role"] for p in paragraphs),
    }


def build_layout(analysis: dict, density: str, style: str, sample_pages: int | None) -> dict:
    """Preserve a continuous flow; Typst decides physical page breaks from real heights."""
    validate_analysis(analysis)
    if density not in DENSITIES:
        raise ValueError(f"density must be one of: {', '.join(sorted(DENSITIES))}")
    if style not in STYLES:
        raise ValueError(f"style must be one of: {', '.join(sorted(STYLES))}")
    if sample_pages is not None and sample_pages < 1:
        raise ValueError("sample_pages must be at least 1")

    # ``pages`` are flow sections separated only by an explicit author-requested
    # page break. They are not predicted physical pages. This avoids the old
    # paragraph/character caps that produced mostly empty sheets.
    pages: list[dict] = []
    current: list[dict] = []

    def flush() -> None:
        nonlocal current
        if not current:
            return
        page_no = len(pages) + 1
        pages.append(
            {
                "number": page_no,
                "paragraphs": current,
                "summary": _page_summary(current),
            }
        )
        current = []

    for paragraph in analysis["paragraphs"]:
        item = copy.deepcopy(paragraph)
        _add_typst_offsets(item)
        if item.get("page_break_before") and current:
            flush()
        current.append(item)
    flush()

    return {
        "layout_version": "2.0",
        "title": analysis["title"],
        "density": density,
        "style": style,
        "export_pages": sample_pages,
        "is_sample": sample_pages is not None,
        "source": copy.deepcopy(analysis.get("source", {})),
        "pages": pages,
        "global_summary": copy.deepcopy(analysis["global_summary"]),
        "rendered_paragraph_ids": [p["id"] for page in pages for p in page["paragraphs"]],
    }
