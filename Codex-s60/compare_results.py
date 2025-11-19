#!/usr/bin/env python
import argparse
import argparse
import json
from pathlib import Path
from typing import Dict, Any
from tabulate import tabulate


def load_json(path: Path):
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def summarize_differences(pre_results, post_results):
    diffs = []
    pre_map = {r["id"]: r for r in pre_results or []}
    post_map = {r["id"]: r for r in post_results or []}
    ids = sorted(set(pre_map.keys()) | set(post_map.keys()))
    for tc_id in ids:
        pre = pre_map.get(tc_id)
        post = post_map.get(tc_id)
        diffs.append({
            "id": tc_id,
            "name": (pre or post or {}).get("name"),
            "pre_status": (pre or {}).get("response", {}).get("status"),
            "post_status": (post or {}).get("response", {}).get("status"),
            "pre_pass": (pre or {}).get("pass_pre"),
            "post_pass": (post or {}).get("pass_post"),
        })
    return diffs


def main():
    parser = argparse.ArgumentParser(description="Compare Project A and B results")
    parser.add_argument("--project-a", required=True, help="Path to Project A results directory")
    parser.add_argument("--project-b", required=True, help="Path to Project B results directory")
    parser.add_argument("--out-dir", required=True, help="Output directory for aggregated results")
    args = parser.parse_args()

    a_results = load_json(Path(args.project_a) / "results_pre.json")
    b_results = load_json(Path(args.project_b) / "results_post.json")
    metrics_a = load_json(Path(args.project_a) / "metrics.json")
    metrics_b = load_json(Path(args.project_b) / "metrics.json")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    diffs = summarize_differences(a_results, b_results)

    compare_report_path = out_dir / "compare_report.md"
    with compare_report_path.open("w", encoding="utf-8") as f:
        f.write("# Compare Report\n\n")
        f.write("## Metrics Overview\n\n")
        f.write(f"- accuracy_pre: {metrics_a.get('accuracy_pre') if metrics_a else 'N/A'}\n")
        f.write(f"- accuracy_post: {metrics_b.get('accuracy_post') if metrics_b else 'N/A'}\n")
        f.write(f"- edge_case_coverage_pre: {metrics_a.get('edge_case_coverage_pre') if metrics_a else 'N/A'}\n")
        f.write(f"- edge_case_coverage_post: {metrics_b.get('edge_case_coverage_post') if metrics_b else 'N/A'}\n\n")
        f.write("## Per-test Summary\n\n")
        table = tabulate(
            [[d["id"], d["name"], d["pre_status"], d["post_status"], d["pre_pass"], d["post_pass"]]
             for d in diffs],
            headers=["ID", "Name", "Pre Status", "Post Status", "Pre Pass", "Post Pass"],
            tablefmt="github"
        )
        f.write(table)
        f.write("\n")

    with (out_dir / "aggregate_results.json").open("w", encoding="utf-8") as f:
        json.dump({
            "project_a_metrics": metrics_a,
            "project_b_metrics": metrics_b,
            "comparison": diffs,
        }, f, indent=2)


if __name__ == "__main__":
    main()
