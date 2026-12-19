"""Validate model-produced learning analysis without coupling it to layout."""

from __future__ import annotations

from collections.abc import Mapping


ANNOTATION_TYPES = {
    "difficult_word",
    "uncommon_sense",
    "collocation",
    "expression",
    "grammar",
    "sentence_structure",
    "logic",
}
SIDES = {"left", "right"}


class AnalysisError(ValueError):
    """Raised when analysis data cannot be rendered safely."""


def _need(mapping: Mapping, key: str, location: str, expected_type: type | tuple[type, ...]):
    if key not in mapping:
        raise AnalysisError(f"{location} is missing {key!r}")
    value = mapping[key]
    if not isinstance(value, expected_type):
        raise AnalysisError(f"{location}.{key} has invalid type")
    if isinstance(value, str) and not value.strip():
        raise AnalysisError(f"{location}.{key} cannot be empty")
    return value


def validate_analysis(data: dict, *, expected_paragraphs: list[str] | None = None) -> dict:
    """Validate schema essentials and exact non-overlapping annotation offsets."""
    if not isinstance(data, dict):
        raise AnalysisError("analysis root must be an object")
    if data.get("schema_version") != "1.0":
        raise AnalysisError("schema_version must be '1.0'")
    _need(data, "title", "analysis", str)
    paragraphs = _need(data, "paragraphs", "analysis", list)
    if not paragraphs:
        raise AnalysisError("analysis.paragraphs cannot be empty")
    summary = _need(data, "global_summary", "analysis", dict)
    for key in ("main_idea", "structure", "author_attitude", "reflection"):
        _need(summary, key, "analysis.global_summary", str)

    seen_ids: set[str] = set()
    for p_index, paragraph in enumerate(paragraphs):
        location = f"analysis.paragraphs[{p_index}]"
        if not isinstance(paragraph, dict):
            raise AnalysisError(f"{location} must be an object")
        paragraph_id = _need(paragraph, "id", location, str)
        if paragraph_id in seen_ids:
            raise AnalysisError(f"duplicate id: {paragraph_id}")
        seen_ids.add(paragraph_id)
        original = _need(paragraph, "original", location, str)
        _need(paragraph, "translation", location, str)
        _need(paragraph, "main_idea", location, str)
        _need(paragraph, "role", location, str)
        _need(paragraph, "logic", location, str)
        annotations = _need(paragraph, "annotations", location, list)

        sorted_annotations = sorted(annotations, key=lambda item: item.get("start", -1))
        previous_end = -1
        for a_index, annotation in enumerate(sorted_annotations):
            a_location = f"{location}.annotations[{a_index}]"
            if not isinstance(annotation, dict):
                raise AnalysisError(f"{a_location} must be an object")
            annotation_id = _need(annotation, "id", a_location, str)
            if annotation_id in seen_ids:
                raise AnalysisError(f"duplicate id: {annotation_id}")
            seen_ids.add(annotation_id)
            kind = _need(annotation, "type", a_location, str)
            if kind not in ANNOTATION_TYPES:
                raise AnalysisError(f"{a_location}.type is unsupported: {kind}")
            start = _need(annotation, "start", a_location, int)
            end = _need(annotation, "end", a_location, int)
            quote = _need(annotation, "quote", a_location, str)
            _need(annotation, "note", a_location, str)
            side = _need(annotation, "side", a_location, str)
            if side not in SIDES:
                raise AnalysisError(f"{a_location}.side must be left or right")
            if start < 0 or end <= start or end > len(original):
                raise AnalysisError(f"{a_location} has invalid offsets")
            if original[start:end] != quote:
                raise AnalysisError(
                    f"{a_location}.quote does not match offsets: expected {original[start:end]!r}"
                )
            if start < previous_end:
                raise AnalysisError(f"{a_location} annotations overlap")
            previous_end = end
    if expected_paragraphs is not None and [p["original"] for p in paragraphs] != expected_paragraphs:
        raise AnalysisError("analysis paragraphs must match the extracted article verbatim and in order")
    return data
