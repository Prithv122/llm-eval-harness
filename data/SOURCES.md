# Vendored data sources

Everything under `data/suite_a/` and `data/suite_b/` is copied, never edited, from two shipped
sibling repos so that building and testing cases needs no other checkout, no network and no key.
Files marked "filtered" are subsets; the filter is stated. The source repos were clean (no
uncommitted changes) when copied on 2026-10-23.

Suite A is from `25-structured-extract`, suite B from `24-production-rag`. The SHA column is the
source repo's `HEAD` at copy time; "last changed" is the last commit that touched that path, which
is what pins the bytes.

## Suite A (from `25-structured-extract`, HEAD `9bdcfa4abc1c1928c08370b62ea3a7ba770412d9`)

| Vendored file | Source path | Last changed | Licence | Filtered |
|---|---|---|---|---|
| `data/suite_a/recall_labels.jsonl` | `data/labels/recall_labels.jsonl` | `4dd2d5a` | repo MIT; labels are the repo owner's | no; all 45 rows, sorted by `doc_id` |
| `data/suite_a/documents/<doc_id>.md` (45) | `data/corpus/documents/<doc_id>.md` | `3967e71` | MIT (DuckDB docs) | only the 45 labelled of the 120 corpus documents; bytes unchanged |
| `data/suite_a/ATTRIBUTION.md` | provenance table of `data/README.md` + `data/source/duckdb-web/LICENSE` | n/a | MIT | written here from those two |

The documentation text is verbatim MIT-licensed DuckDB documentation
(`duckdb/duckdb-web` @ `6f6cd1659f0e2ddd1965b1d3f1833e7fc512e7ac`, Copyright 2018-2025
Stichting DuckDB Foundation). Attribution and the licence text are in `suite_a/ATTRIBUTION.md`.

## Suite B (from `24-production-rag`, HEAD `aad2d60f2d6de300b96625f0b945a48d74630ec6`)

| Vendored file | Source path | Last changed | Licence | Filtered |
|---|---|---|---|---|
| `data/suite_b/answers.jsonl` | `eval/results/answers.json` key `rows` | `7af8967` | repo MIT | the 63 of 180 rows whose question is `verified == "accepted"`, one JSON row per line, sorted by `(qid, model)` |
| `data/suite_b/questions.jsonl` | `eval/questions.jsonl` | `9f52d50` | repo MIT | the 21 of 184 questions behind those rows; rows unchanged |
| `data/suite_b/llm_cache.jsonl` | `eval/cache/llm.jsonl` | `7af8967` | repo MIT; passages per `suite_b/ATTRIBUTION.md` | the 63 of 517 entries that are the answer-prompt replies for those rows (one per row, matched by model and question text), sorted by model and prompt; entries unchanged |

Passage text is from DuckDB (MIT), dbt and Dagster (both Apache-2.0) documentation; pinned commits,
the full licence texts and the notice status are in `suite_b/ATTRIBUTION.md`. The 21 questions are the answered questions whose
gold evidence the repo owner accepted by hand.

## Notes

- The sibling HEADs above are later than the SHAs the project brief pinned (`f8f3d7c` for
  `structured-extract`, `f9d3180` for `production-rag`). `git diff` between each brief SHA and
  HEAD shows no change to any source path listed here, so the vendored bytes are the same at
  both.
- `data/cases/A.jsonl` and `data/cases/B.jsonl` are derived files, built by `evalh cases build`
  from the vendored data (and, for B, from `labels/answer_labels.jsonl` joined through
  `labels/item_map.json` when they exist). `data/cases/B_swap.jsonl` is the derived swapped-answer
  regression set (`cases.build_swapped_b`, seed 0): 56 cases, each with another question's answer
  from the same model, labelled `false` by construction, not by a person.
- **Duplicates in suite A.** The sections `extension-0008` and `narrative-0021` are byte-identical
  (two copies of the jemalloc page, `core_extensions/jemalloc.md` and `internals/jemalloc.md`; their heading trails differ only in "jemalloc Extension" vs "jemalloc"), so two (section, setting) pairs occur twice:
  `allocator_background_threads` and `threads`. Both labels agree in each pair. The cases are kept
  (the count 76 is the labelled one) and the second of each pair, the `narrative-0021` case,
  carries `meta["duplicate_of"]` with the id of the first, so an analysis can drop them.
- **Suite A input.** A case's judge input is the section text, the setting name and the heading
  trail (`heading_path`) the labeller saw. The source file path stays in `meta` only.
- **Suite B rows served as a refusal.** In 3 of the 63 rows (`q0034`/llama-3b, `q0035`/llama-3b,
  `q0035`/qwen) the model returned text that `production-rag` could not parse as JSON and served
  its fixed refusal sentence instead; the raw reply is in `llm_cache.jsonl`. They carry
  `meta["pipeline_substituted"] = true` and are dropped by the `B-model-replies` subset.
