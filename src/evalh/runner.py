"""Run one judge over one suite and write the verdicts and a metadata file next to them.

Output layout: ``<out_dir>/<suite>/<judge_id>[.<tag>].jsonl`` (one `Verdict` per line) and
``<out_dir>/<suite>/<judge_id>[.<tag>].meta.json`` (what ran, whether it finished, the cost
ledger and the provenance: git commit, rubric hash, the models that answered).

A run can end three ways, and the meta file says which:

- **complete**: every case judged. Only these are evidence.
- ``stopped: "budget"``: `BudgetExceeded` ended the run. Verdicts so far are kept and the case
  that was not judged is named. No other judge or model is tried.
- ``stopped: "provider_error"``: the model could not be reached (no key, Ollama down, retries
  exhausted). The run ends at once, partial verdicts are kept and the message is recorded. It is
  never turned into a ``label=None`` verdict, because that would score an outage as the judge
  disagreeing with a human. A replay-mode cache miss (`ReplayMiss`) is not caught: replay must
  fail loudly and write nothing.

A smoke run (``--limit``) or a draft run uses a ``tag`` or its own out dir so it can never
replace a full run. As a second line of defence, an incomplete run that would overwrite a
complete one at the same path is written beside it as ``...partial.jsonl`` instead.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .ledger import BudgetExceeded, Price, cost_usd, summarise
from .models import Case, Judge, Verdict, write_verdicts
from .providers import ProviderError, ReplayMiss

ProgressFn = Callable[[int, int, Verdict], None]
"""Called after each judged case as ``(n_done, n_total, verdict)``."""

_UNSAFE = re.compile(r"[^A-Za-z0-9._-]+")
_TAG = re.compile(r"[A-Za-z0-9_-]+")


def safe_name(judge_id: str) -> str:
    """A judge id as a file name that is valid on Windows (``ollama:qwen2.5`` has a colon)."""
    return _UNSAFE.sub("_", judge_id).strip("_") or "judge"


def run_paths(
    out_dir: Path, suite: str, judge_id: str, tag: str | None = None
) -> tuple[Path, Path]:
    """``(verdicts_path, meta_path)`` for a run. A tag adds ``.<tag>`` before the extension."""
    if tag is not None and not _TAG.fullmatch(tag):
        raise ValueError(f"bad run tag {tag!r}: use letters, digits, '_' and '-'")
    stem = safe_name(judge_id) + (f".{tag}" if tag else "")
    suite_dir = Path(out_dir) / suite
    return suite_dir / f"{stem}.jsonl", suite_dir / f"{stem}.meta.json"


def load_run_meta(path: Path) -> dict[str, Any] | None:
    """The meta file of a run, given its meta path or its verdicts path; None if there is none."""
    path = Path(path)
    if path.suffix == ".jsonl":
        path = path.with_name(path.name[: -len(".jsonl")] + ".meta.json")
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def is_complete(meta: dict[str, Any] | None) -> bool:
    """Did this run judge every case it was meant to, without being stopped?

    Reads the ``complete`` flag; a meta file from before the flag existed falls back to
    ``n_done == n_cases and not stopped``. No meta file means not complete.
    """
    if not meta:
        return False
    if "complete" in meta:
        return meta["complete"] is True
    return meta.get("n_done") == meta.get("n_cases") and not meta.get("stopped")


def git_state(
    repo_dir: Path | None = None, ignore: Sequence[str] = ("results",)
) -> tuple[str, bool | None]:
    """``(commit_sha, dirty)`` of the repository, or ``("", None)`` if git is not available.

    ``dirty`` is whether ``git status --porcelain`` lists anything, ignoring the paths in
    `ignore` (the run outputs themselves, which would otherwise make every second run "dirty").
    """

    def git(*args: str) -> str | None:
        try:
            done = subprocess.run(
                ["git", *args],
                cwd=repo_dir,
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
        except (OSError, subprocess.SubprocessError):
            return None
        return done.stdout if done.returncode == 0 else None

    sha = git("rev-parse", "HEAD")
    if sha is None:
        return "", None
    status = git("status", "--porcelain", "--", ":/", *(f":(top,exclude){p}" for p in ignore))
    return sha.strip(), (None if status is None else bool(status.strip()))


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
    stop_message: str = ""
    complete: bool = False
    summary: dict[str, Any] = field(default_factory=dict)


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _existing_run_is_complete(meta_path: Path) -> bool:
    try:
        return is_complete(load_run_meta(meta_path))
    except (ValueError, OSError):
        return False  # an unreadable meta file protects nothing


def run_judge(
    judge: Judge,
    cases: Iterable[Case],
    *,
    out_dir: Path,
    suite: str,
    max_usd: float | None = None,
    price: Price | None = None,
    on_progress: ProgressFn | None = None,
    tag: str | None = None,
    expected_n: int | None = None,
    repo_dir: Path | None = None,
) -> RunResult:
    """Judge every case given (the caller filters) and write the results.

    `max_usd` is this run's allowance, recorded in the meta file. The cap is enforced by the
    `BudgetedProvider` inside the judge; as a second line, when `price` is also given the runner
    stops if the verdicts' own reported usage ever exceeds it. Cases from another suite are
    rejected: suites are never pooled.

    `tag` puts the files at ``<judge>.<tag>.jsonl`` (smoke runs use ``tag="smoke"``). `expected_n`
    is the size of the full suite: a run over fewer cases is then never ``complete``, whatever
    its tag. `repo_dir` is where git is asked for the commit (default: the working directory).
    """
    case_list = list(cases)
    for case in case_list:
        if case.suite != suite:
            raise ValueError(f"case {case.case_id!r} is suite {case.suite!r}, not {suite!r}")

    judge_id = judge.judge_id
    verdicts_path, meta_path = run_paths(out_dir, suite, judge_id, tag)
    git_commit, git_dirty = git_state(repo_dir)

    started = _now()
    verdicts: list[Verdict] = []
    stopped: str | None = None
    stopped_at: str | None = None
    stop_message = ""
    new_call_usd = 0.0

    for index, case in enumerate(case_list):
        try:
            verdict = judge.judge(case)
        except BudgetExceeded as exc:
            stopped, stopped_at, stop_message = "budget", case.case_id, str(exc)
            break
        except ReplayMiss:
            raise
        except ProviderError as exc:
            stopped, stopped_at, stop_message = "provider_error", case.case_id, str(exc)
            break
        verdicts.append(verdict)
        if price is not None and price.is_pinned and not verdict.cached:
            new_call_usd += cost_usd(verdict.prompt_tokens, verdict.completion_tokens, price)
        if on_progress is not None:
            on_progress(len(verdicts), len(case_list), verdict)
        if max_usd is not None and price is not None and new_call_usd > max_usd:
            stopped, stop_message = "budget", f"reported usage passed the run cap ${max_usd}"
            if index + 1 < len(case_list):
                stopped_at = case_list[index + 1].case_id
            break

    complete = (
        stopped is None
        and len(verdicts) == len(case_list)
        and (expected_n is None or len(case_list) == expected_n)
    )

    # An incomplete run never replaces a complete one at the same path.
    beside_complete = not complete and _existing_run_is_complete(meta_path)
    if beside_complete:
        verdicts_path = verdicts_path.with_name(
            verdicts_path.name[: -len(".jsonl")] + ".partial.jsonl"
        )
        meta_path = meta_path.with_name(meta_path.name[: -len(".meta.json")] + ".partial.meta.json")

    rubric = getattr(judge, "rubric", None)
    rubric_hashes = sorted({v.rubric_sha256 for v in verdicts if v.rubric_sha256})
    spec = getattr(judge, "spec", None)
    summary = summarise(verdicts, price)
    meta: dict[str, Any] = {
        "judge_id": judge_id,
        "suite": suite,
        "tag": tag or "",
        "n_cases": len(case_list),
        "n_cases_expected": expected_n,
        "n_done": len(verdicts),
        "complete": complete,
        "stopped": stopped,
        "stopped_at_case": stopped_at,
        "stop_message": stop_message,
        "written_beside_complete_run": beside_complete,
        "max_usd": max_usd,
        "ledger": summary,
        "configured_model": getattr(spec, "model", ""),
        "models": sorted({v.model for v in verdicts if v.model}),
        "rubric_sha256": getattr(rubric, "sha256", None)
        or (rubric_hashes[0] if len(rubric_hashes) == 1 else ""),
        "git_commit": git_commit,
        "git_dirty": git_dirty,
        "started": started,
        "finished": _now(),
    }

    verdicts_path.parent.mkdir(parents=True, exist_ok=True)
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
        stop_message=stop_message,
        complete=complete,
        summary=summary,
    )
