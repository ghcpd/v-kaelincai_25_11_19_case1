import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
A_RESULTS = os.path.join(ROOT, 'Project_A_BaselineOrderService', 'results', 'results_pre.json')
B_RESULTS = os.path.join(ROOT, 'Project_B_RefactoredOrderService', 'results', 'results_post.json')
TEST_DATA = os.path.join(ROOT, 'shared', 'test_data_orders.json')
OUT_DIR = os.path.join(ROOT, 'results')

os.makedirs(OUT_DIR, exist_ok=True)


def load_json(path):
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def main():
    a = load_json(A_RESULTS)
    b = load_json(B_RESULTS)
    test_data = load_json(TEST_DATA)
    # Build dicts by id
    a_map = {c['id']: c for c in a}
    b_map = {c['id']: c for c in b}
    expected_map = {c['id']: c for c in test_data}

    results = []
    metrics = {
        'total': 0,
        'pre_pass': 0,
        'post_pass': 0,
        'regressions': 0,
        'edge_total': 0,
        'edge_pass_pre': 0,
        'edge_pass_post': 0,
    }

    for tid, t in expected_map.items():
        metrics['total'] += 1
        classification = t.get('classification')
        if classification in ('hidden-vulnerability-related','invalid/malformed','non-string input','concurrency/idempotency'):
            metrics['edge_total'] += 1
        exp = t.get('expected')
        a_out = a_map.get(tid, {}).get('output') if a_map.get(tid) else None
        b_out = b_map.get(tid, {}).get('output') if b_map.get(tid) else None
        a_ok = compare_to_expected(a_out, exp)
        b_ok = compare_to_expected(b_out, exp)
        if a_ok:
            metrics['pre_pass'] += 1
        if b_ok:
            metrics['post_pass'] += 1
        if not a_ok and b_ok:
            # improvement, ok
            pass
        if a_ok and not b_ok:
            metrics['regressions'] += 1
        if classification in ('hidden-vulnerability-related','invalid/malformed','non-string input','concurrency/idempotency'):
            if a_ok:
                metrics['edge_pass_pre'] += 1
            if b_ok:
                metrics['edge_pass_post'] += 1
        results.append({'id': tid, 'classification': classification, 'expected': exp, 'pre': {'output': a_out, 'pass': a_ok}, 'post': {'output': b_out, 'pass': b_ok}})

    accuracy_pre = metrics['pre_pass'] / metrics['total'] if metrics['total'] else 0
    accuracy_post = metrics['post_pass'] / metrics['total'] if metrics['total'] else 0
    edge_coverage_pre = metrics['edge_pass_pre'] / metrics['edge_total'] if metrics['edge_total'] else 0
    edge_coverage_post = metrics['edge_pass_post'] / metrics['edge_total'] if metrics['edge_total'] else 0

    final_metrics = {
        'accuracy_pre': accuracy_pre,
        'accuracy_post': accuracy_post,
        'regressions': metrics['regressions'],
        'total': metrics['total'],
        'edge_total': metrics['edge_total'],
        'edge_coverage_pre': edge_coverage_pre,
        'edge_coverage_post': edge_coverage_post,
    }

    with open(os.path.join(OUT_DIR, 'results_compare.json'), 'w', encoding='utf-8') as f:
        json.dump({'results': results, 'metrics': final_metrics}, f, indent=2)
    with open(os.path.join(OUT_DIR, 'metrics.json'), 'w', encoding='utf-8') as f:
        json.dump(final_metrics, f, indent=2)

    # Write a human readable compare report
    with open(os.path.join(OUT_DIR, 'compare_report.md'), 'w', encoding='utf-8') as f:
        f.write('# Comparison Report (Project A vs Project B)\n\n')
        f.write('## Metrics\n')
        f.write(json.dumps(final_metrics, indent=2))
        f.write('\n\n')
        f.write('## Per-test results\n')
        f.write('| Test ID | Classification | Pre Pass | Post Pass | Expected |\n')
        f.write('|---|---|---|---|---|\n')
        for r in results:
            f.write(f"| {r['id']} | {r['classification']} | {r['pre']['pass']} | {r['post']['pass']} | {r['expected']} |\n")
        f.write('\n\n')
        f.write('## Behavioral Differences and Notes\n')
        f.write('- Project B introduces strict validation and pricing checks (e.g., price mismatch) which can cause it to reject malformed inputs the baseline allowed.\n')
        f.write('- Project B supports idempotent order creation via `client_reference`. Baseline does not.\n')
        f.write('- Inventory reservation and error handling are isolated in Project B allowing clearer error reasons and no partial persistence on failure.\n')
        f.write('- Event publishing in Project B is idempotent.\n')
        f.write('\n\n')
        f.write('## Limitations\n')
        f.write('- This is a simplified in-memory simulation; real systems would have external DBs and distributed locks.\n')
        f.write('- Concurrency tests here are limited and may not fully exercise race conditions in a real concurrent environment.\n')

    print('Wrote compare results to', OUT_DIR)


def compare_to_expected(output, expected):
    if output is None:
        return False
    # If expected is a failure reason
    if expected.get('status') == 'FAILED':
        return output.get('status') == 'FAILED' and output.get('failure_reason') == expected.get('failure_reason')
    # For success, compare amounts within small tolerance
    if expected.get('status') == 'SUCCESS':
        if output.get('status') != 'SUCCESS':
            return False
        # Compare totals
        for key in ('total_amount', 'discount_amount', 'payable_amount'):
            if round(output.get(key, 0), 2) != round(expected.get(key, 0), 2):
                return False
        return True
    return False

if __name__ == '__main__':
    main()
