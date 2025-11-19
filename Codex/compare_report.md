# compare_report

## Metrics
- accuracy_pre: 1.0
- accuracy_post: 1.0
- edge_case_coverage_pre: 1.0
- edge_case_coverage_post: 1.0
- regression_count: 0

## Per-test comparison
| Test | Class | Baseline | Refactored | Notes |
| --- | --- | --- | --- | --- |
| normal_valid_coupon | normal | PASS | PASS | Baseline matches expected behavior. |
| boundary_minimal_no_coupon | boundary | PASS | PASS | Baseline historically double-charged shipping; test ensures fix. |
| large_bulk_discount_cap | boundary | PASS | PASS | Baseline must handle amount discounts consistently. |
| invalid_missing_user | invalid/malformed | PASS | PASS | Baseline previously returned generic errors; we now expect consistent code. |
| insufficient_inventory | hidden-vulnerability-related | PASS | PASS | Baseline sometimes reduced inventory before failing; monitor regression. |
| price_mismatch_case | hidden-vulnerability-related | PASS | PASS | Baseline historically accepted mismatched prices; ensure detection. |
| coupon_invalid_type_non_string | non-string input | PASS | PASS | Baseline converted non-strings implicitly; new validation is stricter. |
| complex_metadata_nested | complex-nested | PASS | PASS | Baseline often exploded on nested metadata; confirm resilience. |
| idempotent_repeat | concurrency | PASS | PASS | Baseline deduplicates requests using cached responses. |
| parallel_inventory_pressure | hidden-vulnerability-related | PASS | PASS | Baseline previously allowed second order to continue despite negative inventory. |

## Observations
- Improvements: 0 scenarios now satisfy expectations after refactor.
- No regressions detected against expected Project B behavior.
- Structured services make failures traceable (validation vs inventory vs discount).