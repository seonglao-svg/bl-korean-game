#!/usr/bin/env python3
"""Unified CLI runner for the Rooftop Words Opaque-Box E2E QA Suite (Tiers 1–4).

Usage:
    python3 /home/antigravity/rooftop_words_plot/tests/run_e2e_qa.py \\
        --tier <1|2|3|4|all> \\
        --target <path_to_master_md> \\
        [--json-report <optional_report.json>] \\
        [--verbose]

Exit codes:
    0 : All executed tests in selected tier(s) PASSED (total_run > 0).
    1 : One or more tests FAILED/ERRORED, or 0 tests were discovered.
    2 : Invalid CLI arguments or missing/empty/unreadable/non-UTF-8 --target.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import sys
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import qa_parser  # noqa: E402

TIER_REGISTRY: dict[str, tuple[str, str]] = {
    "1": ("Feature Coverage", "test_tier1_features"),
    "2": ("Boundary & Corner Cases", "test_tier2_boundaries"),
    "3": ("Cross-Feature Interactions", "test_tier3_interactions"),
    "4": ("Playthrough Scenarios", "test_tier4_scenarios"),
}


class StructuredTestResult(unittest.TestResult):
    """Custom unittest TestResult tracking per-test timing and structured failure records."""

    def __init__(self, tier_key: str, verbose: bool = False) -> None:
        super().__init__()
        self.tier_key = tier_key
        self.verbose = verbose
        self.passed_count = 0
        self.failure_records: list[dict[str, str]] = []
        self._test_start: float = 0.0

    def startTest(self, test: unittest.TestCase) -> None:
        super().startTest(test)
        self._test_start = time.perf_counter()

    def addSuccess(self, test: unittest.TestCase) -> None:
        super().addSuccess(test)
        self.passed_count += 1
        if self.verbose:
            ms = (time.perf_counter() - self._test_start) * 1000.0
            print(f"  [PASS] {test.id()} ({ms:.1f}ms)")

    def _record_issue(self, kind: str, test: unittest.TestCase, err: object) -> None:
        tb_str = self._exc_info_to_string(err, test)  # type: ignore[arg-type]
        last_line = ""
        for ln in reversed(tb_str.strip().splitlines()):
            if ln.strip():
                last_line = ln.strip()
                break
        self.failure_records.append(
            {
                "tier": self.tier_key,
                "test_id": test.id(),
                "kind": kind,
                "message": last_line,
                "traceback": tb_str,
            }
        )
        if self.verbose:
            ms = (time.perf_counter() - self._test_start) * 1000.0
            print(f"  [{kind}] {test.id()} ({ms:.1f}ms) -> {last_line}")

    def addFailure(self, test: unittest.TestCase, err: object) -> None:
        super().addFailure(test, err)  # type: ignore[arg-type]
        self._record_issue("FAIL", test, err)

    def addError(self, test: unittest.TestCase, err: object) -> None:
        super().addError(test, err)  # type: ignore[arg-type]
        self._record_issue("ERROR", test, err)

    def addSkip(self, test: unittest.TestCase, reason: str) -> None:
        super().addSkip(test, reason)
        if self.verbose:
            print(f"  [SKIP] {test.id()} -> {reason}")


def _validate_target(target_arg: str) -> Path:
    path = Path(target_arg)
    if not path.exists():
        print(f"ERROR: Target file does not exist: {path}", file=sys.stderr)
        sys.exit(2)
    if not path.is_file():
        print(f"ERROR: Target path is not a regular file: {path}", file=sys.stderr)
        sys.exit(2)
    try:
        size = path.stat().st_size
    except OSError as exc:
        print(f"ERROR: Cannot stat target file {path}: {exc}", file=sys.stderr)
        sys.exit(2)
    if size == 0:
        print(f"ERROR: Target file is empty (0 bytes): {path}", file=sys.stderr)
        sys.exit(2)
    try:
        path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: Target file is unreadable or invalid UTF-8 ({path}): {exc}", file=sys.stderr)
        sys.exit(2)
    return path.resolve()


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Rooftop Words Opaque-Box 4-Tier E2E QA Test Runner"
    )
    parser.add_argument(
        "--tier",
        required=True,
        choices=["1", "2", "3", "4", "all"],
        help="Verification tier to execute (1, 2, 3, 4, or all).",
    )
    parser.add_argument(
        "--target",
        required=True,
        help="Path to the target Traditional Chinese master Markdown file.",
    )
    parser.add_argument(
        "--json-report",
        default=None,
        help="Optional path to write machine-readable JSON QA report.",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Print per-test PASS/FAIL/ERROR lines with timing.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    resolved_target = _validate_target(args.target)

    # Configure target path and prime parse cache once
    os.environ["ROOFTOP_QA_TARGET"] = str(resolved_target)
    qa_parser.set_target_path(resolved_target)
    qa_parser.get_document()

    selected_tiers = ["1", "2", "3", "4"] if args.tier == "all" else [args.tier]
    loader = unittest.TestLoader()

    tier_reports: dict[str, dict[str, object]] = {}
    all_failures: list[dict[str, str]] = []
    total_run = 0
    total_passed = 0
    total_failed = 0
    total_errors = 0
    total_skipped = 0
    t_all_start = time.perf_counter()

    for tier_key in selected_tiers:
        tier_name, module_name = TIER_REGISTRY[tier_key]
        if args.verbose:
            print(f"\n--- Running Tier {tier_key}: {tier_name} ({module_name}) ---")

        t0 = time.perf_counter()
        mod = importlib.import_module(module_name)
        suite = loader.loadTestsFromModule(mod)
        result = StructuredTestResult(tier_key=tier_key, verbose=args.verbose)
        suite.run(result)
        elapsed = time.perf_counter() - t0

        run_cnt = result.testsRun
        fail_cnt = len(result.failures)
        err_cnt = len(result.errors)
        skip_cnt = len(result.skipped)
        pass_cnt = result.passed_count

        tier_reports[tier_key] = {
            "name": tier_name,
            "run": run_cnt,
            "passed": pass_cnt,
            "failed": fail_cnt,
            "errors": err_cnt,
            "skipped": skip_cnt,
            "duration_sec": round(elapsed, 4),
        }
        all_failures.extend(result.failure_records)

        total_run += run_cnt
        total_passed += pass_cnt
        total_failed += fail_cnt
        total_errors += err_cnt
        total_skipped += skip_cnt

    total_duration = time.perf_counter() - t_all_start
    zero_tier = any(int(rep["run"]) == 0 for rep in tier_reports.values())
    overall_passed = (
        total_run > 0
        and not zero_tier
        and total_failed == 0
        and total_errors == 0
        and total_skipped == 0
    )
    exit_code = 0 if overall_passed else 1

    # Print crisp ASCII summary table
    print("\n=== Rooftop Words E2E QA Summary ===")
    print(f"Target : {resolved_target}")
    print(f"Tier   : {args.tier}")
    print("-" * 70)
    print(f"{'Tier':<4} | {'Name':<28} | {'Run':>4} | {'Pass':>4} | {'Fail':>4} | {'Err':>3} | {'Time':>6}")
    print("-" * 70)
    for tier_key in selected_tiers:
        rep = tier_reports[tier_key]
        print(
            f"{tier_key:<4} | {str(rep['name']):<28} | "
            f"{int(rep['run']):>4} | {int(rep['passed']):>4} | "
            f"{int(rep['failed']):>4} | {int(rep['errors']):>3} | "
            f"{float(rep['duration_sec']):>5.2f}s"
        )
    print("-" * 70)
    print(
        f"{'TOTAL':<35} | {total_run:>4} | {total_passed:>4} | "
        f"{total_failed:>4} | {total_errors:>3} | {total_duration:>5.2f}s"
    )
    status_str = "PASS" if overall_passed else "FAIL"
    print(f"RESULT: {status_str} (exit {exit_code})")

    if all_failures:
        print("\n--- Failure & Error Details ---")
        for i, rec in enumerate(all_failures, start=1):
            print(f"\n[{i}] Tier {rec['tier']} | {rec['kind']} | {rec['test_id']}")
            print(f"    {rec['message']}")
            if args.verbose:
                print(rec["traceback"])

    if args.json_report:
        report_path = Path(args.json_report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "target": str(resolved_target),
            "tier_requested": args.tier,
            "python_version": sys.version.split()[0],
            "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "overall_passed": overall_passed,
            "exit_code": exit_code,
            "summary": {
                "total_run": total_run,
                "passed": total_passed,
                "failed": total_failed,
                "errors": total_errors,
                "skipped": total_skipped,
                "duration_sec": round(total_duration, 4),
            },
            "tiers": tier_reports,
            "failures": all_failures,
        }
        report_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
