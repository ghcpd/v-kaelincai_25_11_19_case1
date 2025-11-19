# Placeholder integration runner; will be implemented later.
import json
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, List

from src import order_service

PROJECT_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PROJECT_ROOT.parent
TEST_DATA_PATH = REPO_ROOT / "test_data_orders.json"
RESULTS_DIR = PROJECT_ROOT / "results"
LOGS_DIR = PROJECT_ROOT / "logs"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

EDGE_TAGS = {"boundary", "invalid", "malformed", "hidden-vulnerability", "non-string-input", "complex-nested", "inventory", "coupon", "idempotency", "missing-fields"}


def load_test_cases() -> List[Dict[str, Any]]:
	with TEST_DATA_PATH.open("r", encoding="utf-8") as f:
		return json.load(f)


def compare_response(resp: Dict[str, Any], expected: Dict[str, Any]) -> bool:
	if expected is None:
		return True
	if expected["status"] == "FAILED":
		return resp.get("status") == "FAILED" and resp.get("failure_reason") == expected.get("failure_reason")
	if resp.get("status") != "SUCCESS":
		return False
	# Compare key monetary fields
	for key in ["total_amount", "discount_amount", "payable_amount"]:
		if resp.get(key) != expected.get(key):
			return False
	# Compare items (order matters as per input)
	exp_items = expected.get("items") or []
	resp_items = resp.get("items") or []
	if len(exp_items) != len(resp_items):
		return False
	for exp_item, resp_item in zip(exp_items, resp_items):
		for k in ["sku", "quantity", "final_price"]:
			if resp_item.get(k) != exp_item.get(k):
				return False
	return True


def run_case(tc: Dict[str, Any]) -> Dict[str, Any]:
	order_service.reset_state()
	classification = set(tc.get("classification") or [])
	attempts = 2 if "idempotency" in classification else 1
	responses = []
	for _ in range(attempts):
		resp = order_service.create_order(tc["input"])
		responses.append(resp)
	final_resp = responses[-1]
	passed = compare_response(final_resp, tc.get("expected_project_b"))
	return {
		"id": tc.get("id"),
		"name": tc.get("name"),
		"classification": list(classification),
		"input": tc.get("input"),
		"response": final_resp,
		"responses": responses if len(responses) > 1 else None,
		"expected_project_b": tc.get("expected_project_b"),
		"pass_pre": passed,
		"note_pre": tc.get("expected_project_a_notes"),
	}


def main():
	tcs = load_test_cases()
	results = []
	edge_cases = 0
	edge_pass = 0
	total = len(tcs)
	pass_count = 0
	for tc in tcs:
		res = run_case(tc)
		results.append(res)
		if res["pass_pre"]:
			pass_count += 1
		classification = set(res.get("classification") or [])
		if classification & EDGE_TAGS:
			edge_cases += 1
			if res["pass_pre"]:
				edge_pass += 1
	accuracy_pre = pass_count / total if total else 0.0
	edge_case_coverage_pre = edge_pass / edge_cases if edge_cases else 0.0
	metrics = {
		"accuracy_pre": accuracy_pre,
		"edge_case_coverage_pre": edge_case_coverage_pre,
		"total_cases": total,
		"passed_cases": pass_count,
		"edge_cases": edge_cases,
		"edge_passed": edge_pass,
		"generated_at": datetime.utcnow().isoformat() + "Z",
	}

	with (RESULTS_DIR / "results_pre.json").open("w", encoding="utf-8") as f:
		json.dump(results, f, indent=2)
	with (RESULTS_DIR / "metrics.json").open("w", encoding="utf-8") as f:
		json.dump(metrics, f, indent=2)
	# Simple log
	log_lines = []
	for r in results:
		log_lines.append(f"{r['id']} - {r['name']} - status={r['response'].get('status')} pre_pass={r['pass_pre']}")
	with (LOGS_DIR / "log_pre.txt").open("w", encoding="utf-8") as f:
		f.write("\n".join(log_lines))

	print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
	main()
