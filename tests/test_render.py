import json
import tempfile
import unittest
from pathlib import Path

from pypdf import PdfReader

from scripts.frnlib.render import find_typst, render_notes
from scripts.frnlib.signature import read_signature
from scripts.verify_pdf import _normalized


def minimal_analysis():
    original = "Slow reading reveals how a familiar phrase can change its meaning in context."
    quote = "familiar phrase"
    start = original.index(quote)
    return {
        "schema_version": "1.0",
        "title": "A Small Rendering Test",
        "source": {"path": "input/test.txt", "format": "txt"},
        "paragraphs": [
            {
                "id": "p1",
                "original": original,
                "translation": "慢读让我们发现，一个熟悉的短语如何在语境中改变含义。",
                "main_idea": "Context changes meaning.",
                "role": "提出观点。",
                "logic": "总起。",
                "annotations": [
                    {
                        "id": "p1-a1",
                        "type": "collocation",
                        "start": start,
                        "end": start + len(quote),
                        "quote": quote,
                        "note": "固定搭配：familiar phrase，熟悉的表达。",
                        "side": "right",
                    }
                ],
            }
        ],
        "global_summary": {
            "main_idea": "Read for context, not isolated words.",
            "structure": "Claim -> example.",
            "author_attitude": "Encouraging.",
            "reflection": "Which phrase changed meaning after rereading?",
        },
    }


class RenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (Path(__file__).resolve().parents[1] / "tmp").mkdir(exist_ok=True)

    def test_finds_installed_typst(self):
        self.assertTrue(find_typst().is_file())

    def test_project_signature_is_wired_into_every_page_footer(self):
        project_root = Path(__file__).resolve().parents[1]
        template = (project_root / "templates" / "foreign-reading-notes.typ").read_text(
            encoding="utf-8"
        )
        extensions = (project_root / "templates" / "extensions.typ").read_text(encoding="utf-8")
        self.assertIn("#frn-signature(data.signature)", template)
        self.assertIn("#let frn-signature(signature)", extensions)

    def test_compiles_minimal_pdf(self):
        project_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(dir=project_root / "tmp") as tmp:
            analysis_path = Path(tmp) / "analysis.json"
            analysis_path.write_text(json.dumps(minimal_analysis(), ensure_ascii=False), encoding="utf-8")
            pdf = render_notes(
                analysis_path=analysis_path,
                output_dir=Path(tmp) / "out",
                density="light",
                style="colorful",
                sample_pages=None,
                project_root=project_root,
            )
            self.assertTrue(pdf.is_file())
            self.assertGreater(pdf.stat().st_size, 10_000)
            signature = _normalized(read_signature(project_root))
            for page in PdfReader(str(pdf)).pages:
                self.assertIn(signature, _normalized(page.extract_text()))

    def test_writes_hash_manifest_for_unicode_pdf_name(self):
        project_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(dir=project_root / "tmp") as tmp:
            analysis_path = Path(tmp) / "analysis.json"
            output_dir = Path(tmp) / "out"
            output_name = "外刊精读第六期.pdf"
            analysis_path.write_text(json.dumps(minimal_analysis(), ensure_ascii=False), encoding="utf-8")

            pdf = render_notes(
                analysis_path=analysis_path,
                output_dir=output_dir,
                density="light",
                style="colorful",
                sample_pages=None,
                project_root=project_root,
                output_name=output_name,
            )

            self.assertEqual(pdf.name, output_name)
            manifest = (output_dir / "render.sha256").read_text(encoding="utf-8")
            self.assertIn(output_name, manifest)


if __name__ == "__main__":
    unittest.main()
