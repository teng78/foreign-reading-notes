import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

from scripts.frnlib.signature import read_signature
from scripts.verify_pdf import estimate_primary_content_utilization, text_occurs_in_order


class VerifyPdfTests(unittest.TestCase):
    def test_signature_defaults_to_project_and_accepts_local_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(read_signature(root), "Foreign Reading Notes")
            local = root / "signature.local.txt"
            local.write_text("英文读书会\n", encoding="utf-8-sig")
            self.assertEqual(read_signature(root), "英文读书会")
            local.write_text("   ", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "non-empty"):
                read_signature(root)

    def test_detects_ordered_paragraphs(self):
        text = "Header First paragraph. translation Second paragraph. Footer"
        ok, missing = text_occurs_in_order(text, ["First paragraph.", "Second paragraph."])
        self.assertTrue(ok)
        self.assertEqual(missing, [])

    def test_reports_out_of_order_paragraph(self):
        text = "Second paragraph. First paragraph."
        ok, missing = text_occurs_in_order(text, ["First paragraph.", "Second paragraph."])
        self.assertFalse(ok)
        self.assertEqual(missing, ["Second paragraph."])

    def test_utilization_ignores_isolated_footer_after_large_gap(self):
        image = Image.new("RGB", (600, 900), "white")
        draw = ImageDraw.Draw(image)
        for y in range(80, 430, 25):
            draw.rectangle((80, y, 520, y + 8), fill="black")
        draw.rectangle((80, 810, 520, 818), fill="black")
        utilization = estimate_primary_content_utilization(image)
        self.assertGreater(utilization, 0.35)
        self.assertLess(utilization, 0.60)


if __name__ == "__main__":
    unittest.main()
