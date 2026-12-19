import copy
import json
import unittest
from pathlib import Path

from scripts.frnlib.analysis import AnalysisError, validate_analysis
from scripts.frnlib.article_io import extract_article


def valid_analysis():
    original = "Careful readers notice that the same word can carry a different meaning."
    start = original.index("same word")
    return {
        "schema_version": "1.0",
        "title": "Reading Test",
        "source": {"path": "input/test.txt", "format": "txt"},
        "paragraphs": [
            {
                "id": "p1",
                "original": original,
                "translation": "细心的读者会注意到，同一个词可能表达不同的含义。",
                "main_idea": "Words depend on context.",
                "role": "提出核心观察。",
                "logic": "因果推进。",
                "annotations": [
                    {
                        "id": "p1-a1",
                        "type": "collocation",
                        "start": start,
                        "end": start + len("same word"),
                        "quote": "same word",
                        "note": "搭配示例；用上下文辨义。",
                        "side": "right",
                    }
                ],
            }
        ],
        "global_summary": {
            "main_idea": "Context shapes meaning.",
            "structure": "Observation -> explanation.",
            "author_attitude": "Measured and encouraging.",
            "reflection": "How does context revise a first impression?",
        },
    }


class AnalysisTests(unittest.TestCase):
    def test_demo_analyses_match_their_sources(self):
        root = Path(__file__).resolve().parents[1] / "input"
        for name in ("demo-last-bus", "demo-slow-reading"):
            with self.subTest(name=name):
                article = extract_article(root / f"{name}.md")
                data = json.loads((root / f"{name}.analysis.json").read_text(encoding="utf-8"))
                validate_analysis(data, expected_paragraphs=article["paragraphs"])

    def test_rejects_stale_or_incomplete_analysis(self):
        data = valid_analysis()
        original = data["paragraphs"][0]["original"]
        for expected in ([original + "!"], [original, "Missing paragraph."]):
            with self.assertRaisesRegex(AnalysisError, "verbatim and in order"):
                validate_analysis(data, expected_paragraphs=expected)

    def test_accepts_exact_offsets(self):
        data = valid_analysis()
        self.assertEqual(validate_analysis(data), data)

    def test_repeated_phrase_uses_explicit_occurrence(self):
        data = valid_analysis()
        text = "look again, then look again"
        second = text.rindex("look again")
        paragraph = data["paragraphs"][0]
        paragraph["original"] = text
        paragraph["annotations"][0].update(
            start=second, end=second + len("look again"), quote="look again"
        )
        self.assertEqual(validate_analysis(data)["paragraphs"][0]["annotations"][0]["start"], second)

    def test_rejects_quote_offset_mismatch(self):
        data = valid_analysis()
        data["paragraphs"][0]["annotations"][0]["start"] += 1
        with self.assertRaisesRegex(AnalysisError, "does not match offsets"):
            validate_analysis(data)

    def test_rejects_overlapping_annotations(self):
        data = valid_analysis()
        first = data["paragraphs"][0]["annotations"][0]
        other = copy.deepcopy(first)
        other["id"] = "p1-a2"
        other["start"] += 2
        other["quote"] = data["paragraphs"][0]["original"][other["start"] : other["end"]]
        data["paragraphs"][0]["annotations"].append(other)
        with self.assertRaisesRegex(AnalysisError, "overlap"):
            validate_analysis(data)


if __name__ == "__main__":
    unittest.main()
