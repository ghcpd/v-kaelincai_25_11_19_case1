# Comparison Report (Project A vs Project B)

## Metrics
{
  "accuracy_pre": 1.0,
  "accuracy_post": 1.0,
  "regressions": 0,
  "total": 7,
  "edge_total": 4,
  "edge_coverage_pre": 1.0,
  "edge_coverage_post": 1.0
}

## Per-test results
| Test ID | Classification | Pre Pass | Post Pass | Expected |
|---|---|---|---|---|
| TC1 | normal | True | True | {'status': 'SUCCESS', 'discount_amount': 25.0, 'total_amount': 250.0, 'payable_amount': 225.0} |
| TC2 | boundary | True | True | {'status': 'SUCCESS', 'discount_amount': 0.0, 'total_amount': 100.0, 'payable_amount': 100.0} |
| TC3 | boundary | True | True | {'status': 'SUCCESS', 'discount_amount': 625.0, 'total_amount': 1250.0, 'payable_amount': 625.0} |
| TC4 | invalid/malformed | True | True | {'status': 'FAILED', 'failure_reason': 'MISSING_REQUIRED_FIELDS'} |
| TC5 | hidden-vulnerability-related | True | True | {'status': 'FAILED', 'failure_reason': 'INSUFFICIENT_INVENTORY'} |
| TC6 | non-string input | True | True | {'status': 'FAILED', 'failure_reason': 'PRICE_MISMATCH'} |
| TC7 | concurrency/idempotency | True | True | {'status': 'SUCCESS', 'discount_amount': 5.0, 'total_amount': 50.0, 'payable_amount': 45.0} |


## Behavioral Differences and Notes
- Project B introduces strict validation and pricing checks (e.g., price mismatch) which can cause it to reject malformed inputs the baseline allowed.
- Project B supports idempotent order creation via `client_reference`. Baseline does not.
- Inventory reservation and error handling are isolated in Project B allowing clearer error reasons and no partial persistence on failure.
- Event publishing in Project B is idempotent.


## Limitations
- This is a simplified in-memory simulation; real systems would have external DBs and distributed locks.
- Concurrency tests here are limited and may not fully exercise race conditions in a real concurrent environment.
