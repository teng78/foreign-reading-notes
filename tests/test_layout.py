import unittest

from scripts.frnlib.layout import build_layout


def analysis_with_paragraphs(count=5):
    paragraphs = []
    for index in range(count):
        text = f"Paragraph {index + 1} explains one carefully bounded idea."
        paragraphs.append(
            {
                "id": f"p{index + 1}",
                "original": text,
                "translation": f"第 {index + 1} 段译文。",
                "main_idea": f"Idea {index + 1}",
                "role": "推进论证。",
                "logic": "递进。",
                "annotations": [],
            }
        )
    return {
        "schema_version": "1.0",
        "title": "Layout Test",
        "source": {"path": "input/test.txt", "format": "txt"},
        "paragraphs": paragraphs,
        "global_summary": {
            "main_idea": "Main",
            "structure": "Structure",
            "author_attitude": "Neutral",
            "reflection": "Question",
        },
    }


class LayoutTests(unittest.TestCase):
    def test_preserves_paragraph_order(self):
        layout = build_layout(analysis_with_paragraphs(), "balanced", "colorful", None)
        ids = [p["id"] for page in layout["pages"] for p in page["paragraphs"]]
        self.assertEqual(ids, ["p1", "p2", "p3", "p4", "p5"])

    def test_layout_is_a_continuous_flow_without_fixed_paragraph_pages(self):
        layout = build_layout(analysis_with_paragraphs(7), "balanced", "colorful", None)
        self.assertEqual(len(layout["pages"]), 1)
        self.assertEqual(len(layout["pages"][0]["paragraphs"]), 7)

    def test_manual_page_break_is_honored(self):
        data = analysis_with_paragraphs(3)
        data["paragraphs"][1]["page_break_before"] = True
        layout = build_layout(data, "dense", "colorful", None)
        self.assertEqual(layout["pages"][0]["paragraphs"][-1]["id"], "p1")
        self.assertEqual(layout["pages"][1]["paragraphs"][0]["id"], "p2")

    def test_sample_pages_export_setting_does_not_truncate_input_content(self):
        layout = build_layout(analysis_with_paragraphs(6), "light", "colorful", 1)
        ids = [p["id"] for page in layout["pages"] for p in page["paragraphs"]]
        self.assertEqual(ids, ["p1", "p2", "p3", "p4", "p5", "p6"])
        self.assertEqual(layout["export_pages"], 1)

    def test_adds_utf8_offsets_without_changing_unicode_analysis_offsets(self):
        data = analysis_with_paragraphs(1)
        original = "前缀—quoted phrase"
        quote = "quoted phrase"
        start = original.index(quote)
        end = start + len(quote)
        data["paragraphs"][0]["original"] = original
        data["paragraphs"][0]["annotations"] = [
            {
                "id": "p1-a1",
                "type": "expression",
                "quote": quote,
                "start": start,
                "end": end,
                "note": "表达说明。",
                "side": "left",
            }
        ]

        layout = build_layout(data, "balanced", "colorful", None)
        annotation = layout["pages"][0]["paragraphs"][0]["annotations"][0]

        self.assertEqual(annotation["start"], start)
        self.assertEqual(annotation["end"], end)
        self.assertEqual(annotation["typst_start"], len(original[:start].encode("utf-8")))
        self.assertEqual(annotation["typst_end"], len(original[:end].encode("utf-8")))


if __name__ == "__main__":
    unittest.main()
