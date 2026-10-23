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

Passage text is from DuckDB (MIT), dbt and Dagster (both Apache-2.0) documentation; pinned commits
and licences are in `suite_b/ATTRIBUTION.md`. The 21 questions are the answered questions whose
gold evidence the repo owner accepted by hand.

## Notes

- The sibling HEADs above are later than the SHAs the project brief pinned (`f8f3d7c` for
  `structured-extract`, `f9d3180` for `production-rag`). `git diff` between each brief SHA and
  HEAD shows no change to any source path listed here, so the vendored bytes are the same at
  both.
- `data/cases/A.jsonl` and `data/cases/B.jsonl` are derived files, built by `evalh cases build`
  from the vendored data (and, for B, from `labels/answer_labels.jsonl` when it exists).
