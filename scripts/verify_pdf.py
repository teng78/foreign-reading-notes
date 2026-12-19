"""Acceptance checks for rendered foreign-reading-notes PDFs."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.frnlib.signature import read_signature


def _normalized(text: str) -> str:
    text = text.replace("\u00ad", "")
    text = re.sub(r"\s+", "", text)
    # PDF line breaking may insert discretionary hyphens (infra-structure).
    # Ignore all intra-word ASCII hyphens on both expected and extracted text;
    # exact source fidelity is already enforced by analysis validation.
    return re.sub(r"(?<=[A-Za-z])-(?=[A-Za-z])", "", text)


def text_occurs_in_order(text: str, paragraphs: list[str]) -> tuple[bool, list[str]]:
    """Return whether normalized paragraph texts occur in the requested order."""
    haystack = _normalized(text)
    cursor = 0
    missing: list[str] = []
    for paragraph in paragraphs:
        needle = _normalized(paragraph)
        position = haystack.find(needle, cursor)
        if position < 0:
            missing.append(paragraph)
        else:
            cursor = position + len(needle)
    return not missing, missing


def estimate_primary_content_utilization(image) -> float:
    """Estimate vertical use by meaningful content, ignoring rules and a detached footer."""
    image = image.convert("RGB")
    width, height = image.size
    usable_top = round(height * 0.055)
    usable_bottom = round(height * 0.945)
    row_threshold = max(8, width // 100)
    active: list[int] = []
    pixels = image.load()
    for y in range(usable_top, usable_bottom):
        ink = 0
        for x in range(width):
            red, green, blue = pixels[x, y]
            if min(red, green, blue) < 210:
                ink += 1
                if ink >= row_threshold:
                    active.append(y)
                    break
    if not active:
        return 0.0

    gap_limit = max(36, round(height * 0.045))
    primary_end = active[0]
    previous = active[0]
    for y in active[1:]:
        if y - previous > gap_limit:
            break
        primary_end = y
        previous = y
    padding = max(4, round(height * 0.006))
    primary_end = min(usable_bottom, primary_end + padding)
    return max(0.0, min(1.0, (primary_end - usable_top) / (usable_bottom - usable_top)))


def verify_pdf(
    pdf_path: Path,
    analysis_path: Path,
    output_dir: Path,
    expected_pages: int | None,
    min_content_utilization: float = 0.0,
) -> dict:
    try:
        from PIL import Image, ImageChops
        from pypdf import PdfReader
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("PDF verification requires Pillow and pypdf") from exc

    pdf_path = pdf_path.resolve()
    analysis = json.loads(analysis_path.read_text(encoding="utf-8"))
    output_dir.mkdir(parents=True, exist_ok=True)
    reader = PdfReader(str(pdf_path))
    extracted_pages = [(page.extract_text() or "") for page in reader.pages]
    extracted = "\n".join(extracted_pages)
    errors: list[str] = []

    required_signature = _normalized(read_signature(PROJECT_ROOT))
    for index, page_text in enumerate(extracted_pages, 1):
        if required_signature not in _normalized(page_text):
            errors.append(f"page {index} is missing the required bottom-right signature")

    if expected_pages is not None and len(reader.pages) != expected_pages:
        errors.append(f"expected {expected_pages} pages, found {len(reader.pages)}")
    for index, page in enumerate(reader.pages, 1):
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        if abs(width - 595.276) > 2 or abs(height - 841.89) > 2:
            errors.append(f"page {index} is not A4: {width:.2f} x {height:.2f} pt")

    layout_path = pdf_path.parent / "layout.json"
    rendered_ids = None
    is_sample = False
    if layout_path.is_file():
        layout = json.loads(layout_path.read_text(encoding="utf-8"))
        rendered_ids = set(layout.get("rendered_paragraph_ids", []))
        is_sample = bool(layout.get("is_sample"))
    candidates = [
        p for p in analysis["paragraphs"] if rendered_ids is None or p["id"] in rendered_ids
    ]
    if is_sample:
        normalized_extracted = _normalized(extracted)
        paragraphs = []
        cursor = 0
        for paragraph in candidates:
            needle = _normalized(paragraph["original"])
            position = normalized_extracted.find(needle, cursor)
            if position < 0:
                break
            paragraphs.append(paragraph["original"])
            cursor = position + len(needle)
        if not paragraphs:
            errors.append("sample page does not contain a complete original paragraph")
    else:
        paragraphs = [p["original"] for p in candidates]
    ok, missing = text_occurs_in_order(extracted, paragraphs)
    if not ok:
        for paragraph in missing:
            errors.append(f"original paragraph missing or out of order: {paragraph[:80]}")
    checked_originals = set(paragraphs)
    chinese = "".join(p["translation"] for p in candidates if p["original"] in checked_originals)
    chinese_probe = re.findall(r"[\u4e00-\u9fff]", chinese)
    pdftotext = shutil.which("pdftotext")
    poppler_text = extracted
    if pdftotext:
        text_result = subprocess.run(
            [pdftotext, "-layout", str(pdf_path), "-"],
            capture_output=True,
            check=False,
        )
        if text_result.returncode == 0:
            poppler_text = text_result.stdout.decode("utf-8", errors="replace")
    extracted_chinese = re.findall(r"[\u4e00-\u9fff]", poppler_text)
    if chinese_probe and len(extracted_chinese) < max(8, len(chinese_probe) // 4):
        errors.append("too little extractable Chinese text; font embedding or translation output may be broken")

    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        errors.append("pdftoppm is unavailable; visual raster checks were skipped")
        rendered = []
    else:
        page_dir = output_dir / "pages"
        page_dir.mkdir(parents=True, exist_ok=True)
        for stale_page in page_dir.glob("page-*.png"):
            stale_page.unlink()
        prefix = page_dir / "page"
        command = [pdftoppm, "-png", "-r", "120", str(pdf_path), str(prefix)]
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            errors.append(f"pdftoppm failed: {result.stderr.strip()}")
        rendered = sorted(page_dir.glob("page-*.png"))
        if len(rendered) != len(reader.pages):
            errors.append(f"rendered {len(rendered)} images for {len(reader.pages)} PDF pages")
        page_utilization = []
        for index, image_path in enumerate(rendered, 1):
            with Image.open(image_path).convert("RGB") as image:
                white = Image.new("RGB", image.size, "white")
                bbox = ImageChops.difference(image, white).getbbox()
                if bbox is None:
                    errors.append(f"page {index} is blank")
                    continue
                left, top, right, bottom = bbox
                if left < 2 or top < 2 or right > image.width - 2 or bottom > image.height - 2:
                    errors.append(f"page {index} content touches the render boundary")
                utilization = estimate_primary_content_utilization(image)
                page_utilization.append({"page": index, "utilization": round(utilization, 4)})
                if (
                    min_content_utilization > 0
                    and index < len(rendered)
                    and utilization < min_content_utilization
                ):
                    errors.append(
                        f"page {index} primary content utilization {utilization:.1%} "
                        f"is below {min_content_utilization:.1%}"
                    )

    if not pdftoppm:
        page_utilization = []

    report = {
        "pdf": str(pdf_path),
        "pages": len(reader.pages),
        "rendered_pages": [str(path) for path in rendered],
        "original_paragraphs_checked": len(paragraphs),
        "extractable_chinese_characters": len(extracted_chinese),
        "page_utilization": page_utilization,
        "status": "pass" if not errors else "fail",
        "errors": errors,
    }
    (output_dir / "verification-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, required=True)
    parser.add_argument("--analysis", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--expected-pages", type=int)
    parser.add_argument("--min-content-utilization", type=float, default=0.0)
    args = parser.parse_args(argv)
    report = verify_pdf(
        args.pdf,
        args.analysis,
        args.output_dir,
        args.expected_pages,
        args.min_content_utilization,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
