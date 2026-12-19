import tempfile
import unittest
from pathlib import Path

from scripts.frnlib.article_io import extract_article


class ArticleIoTests(unittest.TestCase):
    def test_txt_keeps_order_and_uses_filename_as_title(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "slow-reading.txt"
            path.write_text("First paragraph.\n\nSecond paragraph.\n", encoding="utf-8")
            article = extract_article(path)
        self.assertEqual(article["title"], "slow-reading")
        self.assertEqual(article["paragraphs"], ["First paragraph.", "Second paragraph."])

    def test_markdown_extracts_heading_and_strips_inline_markup(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "article.md"
            path.write_text(
                "# A Better Question\n\nWe read **carefully** and [compare](https://example.com) ideas.\n\n"
                "## Notes\n\nA final *paragraph*.\n",
                encoding="utf-8",
            )
            article = extract_article(path)
        self.assertEqual(article["title"], "A Better Question")
        self.assertEqual(
            article["paragraphs"],
            ["We read carefully and compare ideas.", "A final paragraph."],
        )

    def test_course_transcript_keeps_only_english_article_body(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "course.txt"
            path.write_text(
                "中文课程导读\n\n"
                "英文原文\n\n"
                "Why Careful Reading Matters\n\n"
                "By Ada Reader\n\n"
                "First English body paragraph.\n\n"
                "Second English body paragraph.\n\n"
                "【内容拓展】\n\n"
                "中文扩展材料。\n\n"
                "生词好句\n\n"
                "1.careful adj. 仔细的\n",
                encoding="utf-8",
            )
            article = extract_article(path)
        self.assertEqual(article["title"], "Why Careful Reading Matters")
        self.assertEqual(article["author"], "Ada Reader")
        self.assertEqual(article["content_scope"], "english_body")
        self.assertEqual(
            article["paragraphs"],
            ["First English body paragraph.", "Second English body paragraph."],
        )

    def test_course_transcript_stops_at_vocabulary_appendix(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "course.txt"
            path.write_text(
                "英文原文\n\nTitle\n\nBy Writer\n\nOnly body.\n\n"
                "生词好句\n\n1.body n. 正文\n",
                encoding="utf-8",
            )
            article = extract_article(path)
        self.assertEqual(article["paragraphs"], ["Only body."])

    def test_course_transcript_uses_numbered_reading_section_after_vocabulary_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "course.txt"
            path.write_text(
                "英文原文\n\nTitle\n\nBy Writer\n\n1. 词汇预习\n\nword list\n\n"
                "3. 文章精读\n\nTitle\n\nFirst body paragraph.\n\nSecond body paragraph.\n\n"
                "4. 原创故事\n\nappendix text\n",
                encoding="utf-8",
            )
            article = extract_article(path)
        self.assertEqual(article["title"], "Title")
        self.assertEqual(article["author"], "Writer")
        self.assertEqual(article["paragraphs"], ["First body paragraph.", "Second body paragraph."])

    def test_plain_text_title_and_byline_are_metadata_not_body(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "essay.txt"
            path.write_text(
                "The Long Middle\n\nBy Alex Writer\n\nFirst body paragraph.\n\nSecond body paragraph.\n",
                encoding="utf-8",
            )
            article = extract_article(path)
        self.assertEqual(article["title"], "The Long Middle")
        self.assertEqual(article["author"], "Alex Writer")
        self.assertEqual(article["content_scope"], "english_body")
        self.assertEqual(article["paragraphs"], ["First body paragraph.", "Second body paragraph."])

    def test_markdown_course_section_headings_are_recognized(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "course.md"
            path.write_text(
                "# 中文课程标题\n\n中文导读。\n\n"
                "## 英文原文\n\nEnglish Title\n\nBy Writer\n\nEnglish body.\n\n"
                "## 生词好句\n\n1.body n. 正文\n",
                encoding="utf-8",
            )
            article = extract_article(path)
        self.assertEqual(article["title"], "English Title")
        self.assertEqual(article["paragraphs"], ["English body."])

    def test_rejects_unsupported_extension(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "article.pdf"
            path.write_bytes(b"not a pdf")
            with self.assertRaisesRegex(ValueError, "TXT, Markdown, or DOCX"):
                extract_article(path)

    def test_docx_reads_title_style_and_body_paragraphs(self):
        try:
            from docx import Document
        except ImportError:
            self.skipTest("python-docx is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "article.docx"
            document = Document()
            document.add_heading("A DOCX Article", level=0)
            document.add_paragraph("First body paragraph.")
            document.add_paragraph("Second body paragraph.")
            document.save(path)
            article = extract_article(path)
        self.assertEqual(article["title"], "A DOCX Article")
        self.assertEqual(
            article["paragraphs"],
            ["First body paragraph.", "Second body paragraph."],
        )


if __name__ == "__main__":
    unittest.main()
