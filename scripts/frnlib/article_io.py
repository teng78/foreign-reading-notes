"""Extract ordered English paragraphs from supported article files."""

from __future__ import annotations

import re
from pathlib import Path


SUPPORTED_SUFFIXES = {".txt", ".md", ".markdown", ".docx"}
ENGLISH_BODY_MARKERS = {"英文原文", "english original", "original article"}
ENGLISH_BODY_END_MARKERS = {
    "【内容拓展】",
    "内容拓展",
    "【生词好句】",
    "生词好句",
    "vocabulary",
    "vocabulary notes",
}
COURSE_READING_MARKERS = {"文章精读", "article reading", "article study"}
COURSE_READING_END_MARKERS = {"原创故事", "你问我答", "生词好句", "vocabulary"}


def _clean_markdown_inline(text: str) -> str:
    text = re.sub(r"!\[([^]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"(?<!\\)(\*\*|__)(.+?)\1", r"\2", text)
    text = re.sub(r"(?<!\\)(\*|_)(.+?)\1", r"\2", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\\([*_`\[\]])", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def _extract_markdown(path: Path) -> tuple[str, list[str]]:
    raw = path.read_text(encoding="utf-8-sig")
    lines = raw.splitlines()
    title = path.stem
    for line in lines:
        match = re.match(r"^#\s+(.+?)\s*$", line)
        if match:
            title = _clean_markdown_inline(match.group(1))
            break

    filtered: list[str] = []
    in_fence = False
    for line in lines:
        if re.match(r"^\s*```", line):
            in_fence = not in_fence
            continue
        if in_fence:
            filtered.append("")
            continue
        heading = re.match(r"^\s*#{1,6}\s+(.+?)\s*$", line)
        if heading:
            heading_text = _clean_markdown_inline(heading.group(1))
            normalized = heading_text.casefold()
            if normalized in ENGLISH_BODY_MARKERS or normalized in ENGLISH_BODY_END_MARKERS:
                filtered.extend([heading_text, ""])
            else:
                filtered.append("")
            continue
        if re.match(r"^\s*([-*_])(?:\s*\1){2,}\s*$", line):
            filtered.append("")
            continue
        filtered.append(line)
    blocks = re.split(r"\n\s*\n", "\n".join(filtered))
    paragraphs = []
    for block in blocks:
        block = re.sub(r"^\s*>\s?", "", block, flags=re.MULTILINE)
        block = re.sub(r"^\s*[-+*]\s+", "", block, flags=re.MULTILINE)
        cleaned = _clean_markdown_inline(" ".join(block.splitlines()))
        if cleaned:
            paragraphs.append(cleaned)
    return title, paragraphs


def _extract_docx(path: Path) -> tuple[str, list[str]]:
    try:
        from docx import Document
    except ImportError as exc:  # pragma: no cover - environment-specific message
        raise RuntimeError("DOCX input requires python-docx; run pip install -r requirements.txt") from exc

    document = Document(path)
    title = path.stem
    paragraphs: list[str] = []
    for paragraph in document.paragraphs:
        text = re.sub(r"\s+", " ", paragraph.text).strip()
        if not text:
            continue
        if paragraph.style and paragraph.style.name.lower() == "title" and title == path.stem:
            title = text
            continue
        paragraphs.append(text)
    return title, paragraphs


def _select_course_english_body(title: str, paragraphs: list[str]) -> tuple[str, str, list[str], str]:
    """Select the English article body from a mixed-language course transcript."""
    marker_index = next(
        (
            index
            for index, paragraph in enumerate(paragraphs)
            if paragraph.strip().casefold() in ENGLISH_BODY_MARKERS
        ),
        None,
    )
    if marker_index is None:
        return title, "", paragraphs, "full"

    section = paragraphs[marker_index + 1 :]
    if not section:
        raise ValueError("The English article marker is present, but no English content follows it")

    article_title = section[0]
    cursor = 1
    author = ""
    if cursor < len(section):
        byline = re.match(r"^by\s+(.+?)\s*$", section[cursor], flags=re.IGNORECASE)
        if byline:
            author = byline.group(1)
            cursor += 1

    remaining = section[cursor:]

    # Some course transcripts place a vocabulary preview between the English
    # heading and a later numbered “文章精读” section. Select only that reading
    # section, and stop before the next numbered course activity or appendix.
    def normalize_course_heading(value: str) -> str:
        return re.sub(r"^\s*\d+[.、]\s*", "", value.strip()).casefold()

    reading_index = next(
        (
            index
            for index, paragraph in enumerate(remaining)
            if normalize_course_heading(paragraph) in COURSE_READING_MARKERS
        ),
        None,
    )
    if reading_index is not None:
        remaining = remaining[reading_index + 1 :]
        if remaining and remaining[0] == article_title:
            remaining = remaining[1:]

    body: list[str] = []
    for paragraph in remaining:
        normalized = paragraph.strip().casefold()
        if (
            normalized in ENGLISH_BODY_END_MARKERS
            or normalized.startswith("【内容拓展】")
            or normalize_course_heading(paragraph) in COURSE_READING_END_MARKERS
        ):
            break
        body.append(paragraph)
    if not body:
        raise ValueError("The English article section does not contain body paragraphs")
    return article_title, author, body, "english_body"


def _select_plain_text_title_and_byline(title: str, paragraphs: list[str]) -> tuple[str, str, list[str], str]:
    """Promote a standalone English heading and byline out of plain-text body content."""
    if len(paragraphs) < 3:
        return title, "", paragraphs, "full"
    heading, byline = paragraphs[0], paragraphs[1]
    author = re.match(r"^by\s+([A-Z][\w .'-]+?)\s*$", byline, flags=re.IGNORECASE)
    looks_like_heading = len(heading) <= 160 and not re.search(r"[.!?。！？]$", heading)
    if not author or not looks_like_heading:
        return title, "", paragraphs, "full"
    return heading, author.group(1), paragraphs[2:], "english_body"


def extract_article(path: Path | str) -> dict:
    """Return title and ordered paragraphs from TXT, Markdown, or DOCX."""
    path = Path(path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Article not found: {path}")
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise ValueError("Input must be TXT, Markdown, or DOCX")

    if suffix in {".md", ".markdown"}:
        title, paragraphs = _extract_markdown(path)
    elif suffix == ".docx":
        title, paragraphs = _extract_docx(path)
    else:
        raw = path.read_text(encoding="utf-8-sig")
        paragraphs = [re.sub(r"\s+", " ", part).strip() for part in re.split(r"\n\s*\n", raw)]
        paragraphs = [part for part in paragraphs if part]
        title = path.stem

    if not paragraphs:
        raise ValueError(f"No article paragraphs found in {path}")
    title, author, paragraphs, content_scope = _select_course_english_body(title, paragraphs)
    if content_scope == "full":
        title, author, paragraphs, content_scope = _select_plain_text_title_and_byline(title, paragraphs)
    return {
        "title": title,
        "author": author,
        "content_scope": content_scope,
        "source_path": str(path),
        "format": suffix.lstrip("."),
        "paragraphs": paragraphs,
    }
