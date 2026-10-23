"""Run one judge over one suite and write the verdicts and a metadata file next to them.

Output layout: ``<out_dir>/<suite>/<judge_id>.jsonl`` (one `Verdict` per line) and
``<out_dir>/<suite>/<judge_id>.meta.json`` (what ran, whether it was stopped, the cost ledger).

The runner is where a budget stop becomes a recorded result. When a judge lets `BudgetExceeded`
propagate, the run ends at once: verdicts so far are kept, the meta file says
``stopped: "budget"`` and names the case that was not judged, and no other judge or model is
tried. Whoever reads the results sees a partial run labelled as partial, never a quietly
substituted judge.
"""

from __future__ import annotations

import json
import os
import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .ledger import BudgetExceeded, Price, cost_usd, summarise
from .models import Case, Judge, Verdict, write_verdicts

ProgressFn = Callable[[int, int, Verdict], None]
"""Called after each judged case as ``(n_done, n_total, verdict)``."""

_UNSAFE = re.compile(r"[^A-Za-z0-9._-]+")


def safe_name(judge_id: str) -> str:
    """A judge id as a file name that is valid on Windows (``ollama:qwen2.5`` has a colon)."""
    return _UNSAFE.sub("_", judge_id).strip("_") or "judge"


@dataclass
class RunResult:
    judge_id: str
    suite: str
    verdicts: list[Verdict]
    meta: dict[str, Any]
    verdicts_path: Path
    meta_path: Path
    stopped: str | None = None
    stopped_at_case: str | None = None
    summary: dict[str, Any] = field(default_factory=dict)


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def run_judge(
    judge: Judge,
    cases: Iterable[Case],
    *,
    out_dir: Path,
    suite: str,
    max_usd: float | None = None,
    price: Price | None = None,
    on_progress: ProgressFn | None = None,
) -> RunResult:
    """Judge every case given (the caller filters) and write the results.

    `max_usd` is recorded in the meta file. The cap is enforced by the `BudgetedProvider` inside
    the judge; as a second line, when `price` is also given the runner stops if the verdicts'
    own reported usage ever exceeds the cap. Cases from another suite are rejected: suites are
    never pooled.
    """
    case_list = list(cases)
    for case in case_list:
        if case.suite != suite:
            raise ValueError(f"case {case.case_id!r} is suite {case.suite!r}, not {suite!r}")

    judge_id = judge.judge_id
    suite_dir = Path(out_dir) / suite
    suite_dir.mkdir(parents=True, exist_ok=True)
    verdicts_path = suite_dir / f"{safe_name(judge_id)}.jsonl"
    meta_path = suite_dir / f"{safe_name(judge_id)}.meta.json"

    started = _now()
    verdicts: list[Verdict] = []
    stopped: str | None = None
    stopped_at: str | None = None
    new_call_usd = 0.0

    for index, case in enumerate(case_list):
        try:
            verdict = judge.judge(case)
        except BudgetExceeded:
            stopped, stopped_at = "budget", case.case_id
            break
        verdicts.append(verdict)
        if price is not None and price.is_pinned and not verdict.cached:
            new_call_usd += cost_usd(verdict.prompt_tokens, verdict.completion_tokens, price)
        if on_progress is not None:
            on_progress(len(verdicts), len(case_list), verdict)
        if max_usd is not None and price is not None and new_call_usd > max_usd:
            stopped = "budget"
            if index + 1 < len(case_list):
                stopped_at = case_list[index + 1].case_id
            break

    summary = summarise(verdicts, price)
    meta: dict[str, Any] = {
        "judge_id": judge_id,
        "suite": suite,
        "n_cases": len(case_list),
        "n_done": len(verdicts),
        "stopped": stopped,
        "stopped_at_case": stopped_at,
        "max_usd": max_usd,
        "ledger": summary,
        "started": started,
        "finished": _now(),
    }

    # Write beside the target, then rename: a reader never sees half a file.
    tmp_verdicts = verdicts_path.with_name(verdicts_path.name + ".tmp")
    write_verdicts(tmp_verdicts, verdicts)
    os.replace(tmp_verdicts, verdicts_path)
    tmp_meta = meta_path.with_name(meta_path.name + ".tmp")
    tmp_meta.write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp_meta, meta_path)

    return RunResult(
        judge_id=judge_id,
        suite=suite,
        verdicts=verdicts,
        meta=meta,
        verdicts_path=verdicts_path,
        meta_path=meta_path,
        stopped=stopped,
        stopped_at_case=stopped_at,
        summary=summary,
    )
