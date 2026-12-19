---
name: foreign-reading-notes
description: Create bilingual, deeply annotated English-article reading notes as verified Typst PDFs from TXT, Markdown, or DOCX. Use when the user asks to 精读、批注、翻译或生成外刊学习笔记；do not use for ordinary PDF conversion without language analysis.
---

# Foreign Reading Notes

Turn one English article into a reusable analysis JSON, a one-page proof, and a visually verified full PDF. Work from this repository root; do not reclone Deixis or modify other Skills.

## Inputs and defaults

- Accept `.txt`, `.md`, `.markdown`, or `.docx`.
- For mixed course transcripts containing an `英文原文` section, extract only the English title, byline metadata, and English body. Stop before `【内容拓展】` or `生词好句`; do not analyze or render the Chinese introduction or vocabulary appendix.
- Default density is `balanced`; choose `light` for long notes and `dense` only for short annotations.
- Default style is `colorful`.
- Use the active Codex model for analysis. Do not require an OpenAI API key.

## Workflow

1. Read `AGENTS.md` if present, `references/style-guide.md`, and `.agents/skills/foreign-reading-notes/references/analysis-contract.md`. Keep any existing local signature private and intact. Use the repository's Python environment if available.
2. Create a job directory under `output/<article-stem>/` and run:

   ```powershell
   python scripts/foreign_reading_notes.py --input "<path>" --output-dir "<job>\prepared" --density balanced --style colorful --stage prepare
   ```

3. Read `<job>/prepared/article.json`. If the user supplied an analysis file for reproduction, use it directly in the commands below. Otherwise analyze every extracted English-body paragraph with the current model and write `<job>/analysis.json` following the analysis contract. Preserve `article.json.paragraphs` verbatim and in order.
4. Before rendering, programmatically verify every annotation: `original[start:end] == quote`. For repeated text, calculate the requested occurrence and keep its explicit offsets; never let Typst search by phrase.
5. Render the one-page proof first, using `tmp/<article-stem>/sample` as `<proof>`:

   ```powershell
   python scripts/foreign_reading_notes.py --input "<path>" --analysis-json "<job>\analysis.json" --output-dir "<proof>" --density balanced --style colorful --sample-pages 1 --output-name sample-one-page.pdf --stage render
   python scripts/verify_pdf.py --pdf "<proof>\sample-one-page.pdf" --analysis "<proof>\analysis.json" --output-dir "<proof>\qa" --expected-pages 1
   ```

6. Inspect the rendered PNG in `<proof>/qa/pages/`. Check English/Chinese pairing, exact highlights, readable fonts, note collisions, clipping, and page utilization. Physical page breaks are decided by Typst from rendered height. Python may only create a forced break for `page_break_before`. If crowded, shorten only redundant wording or lower density. Preserve all analysis dimensions.
7. Render and verify the full article:

   ```powershell
   python scripts/foreign_reading_notes.py --input "<path>" --analysis-json "<job>\analysis.json" --output-dir "<job>\full" --density balanced --style colorful --output-name full-reading-notes.pdf --stage render
   python scripts/verify_pdf.py --pdf "<job>\full\full-reading-notes.pdf" --analysis "<job>\full\analysis.json" --output-dir "<job>\full\qa"
   ```

8. Inspect every full-render PNG. Review the `page_utilization` values in `verification-report.json`; except for the final page, target 80%-90% without collisions or clipping. Rerun the identical full command once and compare `render.sha256`; if bytes differ, require equivalent page count, extracted order, and visual output, and report the hash limitation.

## Analysis requirements

Cover paragraph translation, difficult words, uncommon senses, collocations, reusable expressions, grammar or sentence structure, paragraph main idea and role, logic transitions, global structure, central idea, author attitude, and one substantive reflection. Use fewer, stronger annotations rather than an indiscriminate word list.

Read [references/analysis-contract.md](references/analysis-contract.md) before writing JSON.

## Failure handling

- If Typst is missing, install `Typst.Typst` with WinGet only when the user authorized dependency installation; otherwise report the exact command.
- The renderer already applies a same-drive Typst package cache. Do not switch to vendored Deixis when a cache download fails; retry once after checking `.typst-cache/packages` and network access.
- On an offset mismatch or overlap, correct the analysis JSON. Never weaken the validator.
- When a page is crowded, try `light`, reduce per-note prose, or add `page_break_before: true` to the next paragraph. Deixis margin notes cannot create a new body page by themselves.
- Stop after two layout repair passes with the same problem and report the affected page plus remaining limitation.

## Acceptance

Do not deliver until tests pass, sample and full PDF checks report `pass`, all original paragraphs appear in order, Chinese renders correctly, no page is blank or cropped, highlights match their exact quote, page notes are legible without serious overlap, and the full article includes the final summary box.
