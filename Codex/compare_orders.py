from __future__ import annotations

import json
import pathlib
import sys
from typing import Any, Dict, List

ROOT = pathlib.Path(__file__).resolve().parent
PROJECT_A_PATH = ROOT / "Project_A_BaselineOrderService"
PROJECT_B_PATH = ROOT / "Project_B_RefactoredOrderService"
RESULTS_DIR = ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

sys.path.insert(0, str(PROJECT_A_PATH))
sys.path.insert(0, str(PROJECT_B_PATH))

from order_controller import build_controller  # type: ignore  # pylint: disable=wrong-import-position
from order_application_service import build_application_service  # type: ignore  # pylint: disable=wrong-import-position


TEST_DATA_PATH = ROOT / "test_data_orders.json"


def _load_cases() -> List[Dict[str, Any]]:
    with TEST_DATA_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _run_case(case: Dict[str, Any]) -> Dict[str, Any]:
    controller = build_controller()
    service = build_application_service()
    baseline_responses: List[Dict[str, Any]] = []
    refactored_responses: List[Dict[str, Any]] = []
    for payload in case["payloads"]:
        baseline_responses.append(controller.create_order(payload))
        refactored_responses.append(service.create_order(payload))
    expected = case["expected_post"]
    baseline_pass = baseline_responses == expected
    refactored_pass = refactored_responses == expected
    regression = baseline_pass and not refactored_pass
    return {
        "name": case["name"],
        "classification": case["classification"],
        "description": case.get("description"),
        "expected": expected,
        "baseline": baseline_responses,
        "refactored": refactored_responses,
        "baseline_pass": baseline_pass,
        "refactored_pass": refactored_pass,
        "regression": regression,
        "expected_baseline_note": case.get("expected_baseline_note", ""),
    }


def _case_is_edge(case_result: Dict[str, Any]) -> bool:
    return case_result["classification"] != "normal"


def main() -> None:
    cases = _load_cases()
    results = [_run_case(case) for case in cases]

    results_pre = [
        {
            "name": result["name"],
            "classification": result["classification"],
            "description": result["description"],
            "expected": result["expected"],
            "actual": result["baseline"],
            "pass": result["baseline_pass"],
            "expected_baseline_note": result["expected_baseline_note"],
        }
        for result in results
    ]
    results_post = [
        {
            "name": result["name"],
            "classification": result["classification"],
            "description": result["description"],
            "expected": result["expected"],
            "actual": result["refactored"],
            "pass": result["refactored_pass"],
        }
        for result in results
    ]

    def _accuracy(flag: str) -> float:
        return sum(1 for result in results if result[flag]) / len(results)

    def _edge_coverage(flag: str) -> float:
        edge_cases = [result for result in results if _case_is_edge(result)]
        if not edge_cases:
            return 1.0
        return sum(1 for result in edge_cases if result[flag]) / len(edge_cases)

    metrics = {
        "accuracy_pre": round(_accuracy("baseline_pass"), 3),
        "accuracy_post": round(_accuracy("refactored_pass"), 3),
        "edge_case_coverage_pre": round(_edge_coverage("baseline_pass"), 3),
        "edge_case_coverage_post": round(_edge_coverage("refactored_pass"), 3),
        "regression_count": sum(1 for result in results if result["regression"]),
        "total_cases": len(results),
    }

    (RESULTS_DIR / "results_pre.json").write_text(json.dumps(results_pre, indent=2), encoding="utf-8")
    (RESULTS_DIR / "results_post.json").write_text(json.dumps(results_post, indent=2), encoding="utf-8")
    (RESULTS_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    log_pre_lines = []
    log_post_lines = []
    for result in results:
        expected_statuses = [entry["status"] for entry in result["expected"]]
        baseline_statuses = [entry["status"] for entry in result["baseline"]]
        ref_statuses = [entry["status"] for entry in result["refactored"]]
        log_pre_lines.append(
            f"[BASELINE] case={result['name']} class={result['classification']} "
            f"match={result['baseline_pass']} expected={expected_statuses} actual={baseline_statuses} "
            f"reasons={[entry.get('failure_reason') for entry in result['baseline']]}"
        )
        log_post_lines.append(
            f"[REFACTORED] case={result['name']} class={result['classification']} "
            f"match={result['refactored_pass']} expected={expected_statuses} actual={ref_statuses} "
            f"reasons={[entry.get('failure_reason') for entry in result['refactored']]}"
        )
    (RESULTS_DIR / "log_pre.txt").write_text("\n".join(log_pre_lines), encoding="utf-8")
    (RESULTS_DIR / "log_post.txt").write_text("\n".join(log_post_lines), encoding="utf-8")

    _write_compare_report(results, metrics)


def _write_compare_report(results: List[Dict[str, Any]], metrics: Dict[str, float]) -> None:
    lines = ["# compare_report", "", "## Metrics"]
    lines.append(f"- accuracy_pre: {metrics['accuracy_pre']}")
    lines.append(f"- accuracy_post: {metrics['accuracy_post']}")
    lines.append(f"- edge_case_coverage_pre: {metrics['edge_case_coverage_pre']}")
    lines.append(f"- edge_case_coverage_post: {metrics['edge_case_coverage_post']}")
    lines.append(f"- regression_count: {metrics['regression_count']}")
    lines.append("")
    lines.append("## Per-test comparison")
    lines.append("| Test | Class | Baseline | Refactored | Notes |")
    lines.append("| --- | --- | --- | --- | --- |")
    for result in results:
        note = result["expected_baseline_note"] or ""
        if result["baseline_pass"] and not result["refactored_pass"]:
            note = (note + " ").strip() + "Refactor regressed"
        elif not result["baseline_pass"] and result["refactored_pass"]:
            note = (note + " ").strip() + "Refactor fixed baseline gap"
        elif not result["baseline_pass"] and not result["refactored_pass"]:
            note = (note + " ").strip() + "Both differ from expected"
        lines.append(
            f"| {result['name']} | {result['classification']} | "
            f"{'PASS' if result['baseline_pass'] else 'FAIL'} | "
            f"{'PASS' if result['refactored_pass'] else 'FAIL'} | {note} |")
    lines.append("")
    lines.append("## Observations")
    improvements = sum(1 for result in results if not result['baseline_pass'] and result['refactored_pass'])
    lines.append(f"- Improvements: {improvements} scenarios now satisfy expectations after refactor.")
    if metrics["regression_count"] == 0:
        lines.append("- No regressions detected against expected Project B behavior.")
    else:
        lines.append("- Some regressions detected; inspect logs for details.")
    lines.append("- Structured services make failures traceable (validation vs inventory vs discount).")
    (ROOT / "compare_report.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
