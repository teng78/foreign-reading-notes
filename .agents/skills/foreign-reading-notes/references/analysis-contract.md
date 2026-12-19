# Analysis contract

Write UTF-8 JSON matching `references/analysis-schema.json` (`schema_version: "1.0"`).

Each paragraph object must contain:

- `id`: stable `p1`, `p2`, ... identifier.
- `original`: exact extracted paragraph, with no rewriting.
- `translation`: faithful Chinese translation.
- `main_idea`, `role`, `logic`: concise learning notes.
- `annotations`: non-overlapping annotations sorted by `start`.
- optional `page_break_before: true` for an intentional layout break.

Each annotation must contain `id`, one supported `type`, integer `start` and `end`, exact `quote`, concise Chinese `note`, and `side` (`left` or `right`). Offsets are zero-based Unicode half-open intervals. Verify with Python slicing. For a repeated phrase, record the exact occurrence's offsets; the same quote may legitimately have different positions.

Supported types: `difficult_word`, `uncommon_sense`, `collocation`, `expression`, `grammar`, `sentence_structure`, and `logic`.

The root `global_summary` needs `main_idea`, `structure`, `author_attitude`, and `reflection`.

Density guidance:

- `light`: about 3-5 annotations per page, longest explanations allowed.
- `balanced`: about 5-8 annotations per page.
- `dense`: up to 16 short annotations per page; avoid long notes and inspect every page.

Prefer at least three different annotation dimensions per paragraph where the text supports them. Never add a forced grammar note merely to hit a quota.
