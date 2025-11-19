# Modular Order Service Refactor Evaluation

## Repository Layout
- `Project_A_BaselineOrderService/` - monolithic legacy controller simulation with inline logic and targeted regression tests.
- `Project_B_RefactoredOrderService/` - modular service architecture with full unit and integration coverage.
- `test_data_orders.json` - canonical scenarios shared by both projects and the comparison harness.
- `compare_orders.py` - executes all structured scenarios against both projects, records metrics, and generates reports under `results/`.
- `run_all.sh` - convenience script that executes both projects' test suites and the comparison harness.

## Setup
Each project bundles its own virtual environment scripts.
```bash
./Project_A_BaselineOrderService/setup.sh
./Project_B_RefactoredOrderService/setup.sh
```
> These scripts expect a Bash-compatible shell (Git Bash, WSL, or macOS/Linux terminal).

The root-level workflow is:
```bash
./run_all.sh
```
This command sequentially triggers both `run_tests.sh` scripts and then invokes `compare_orders.py` to aggregate JSON results, logs, metrics, and `compare_report.md`.

## Shared Test Cases
All suites consume `test_data_orders.json`. Each case captures the desired refactored (Project B) outcome and optional notes about the baseline.
1. **normal_valid_coupon** (normal) - canonical happy path with a valid percentage coupon, nested metadata, and deterministic totals.
2. **boundary_minimal_no_coupon** (boundary) - minimal purchase exercising shipping fee handling for small carts.
3. **large_bulk_discount_cap** (boundary) - large purchase with an amount coupon to ensure high totals stay stable.
4. **invalid_missing_user** (invalid/malformed) - verifies structural validation fires before any business logic.
5. **insufficient_inventory** (hidden-vulnerability-related) - asks for more stock than exists to stress the inventory gate.
6. **price_mismatch_case** (hidden-vulnerability-related) - simulates a tampered client unit price to confirm the authoritative price wins.
7. **coupon_invalid_type_non_string** (non-string input) - sends a numeric coupon to test hardened validation paths.
8. **complex_metadata_nested** (complex-nested) - pushes deeply nested metadata and unexpected keys to confirm parsing robustness.
9. **idempotent_repeat** (concurrency) - repeats the same payload with a client reference to assert idempotent repository behavior.
10. **parallel_inventory_pressure** (hidden-vulnerability-related) - sequential requests for a scarce SKU where the second must fail after the first consumes stock.

## Running Tests and Collecting Evidence
- **Project A**: `cd Project_A_BaselineOrderService && ./run_tests.sh`
- **Project B**: `cd Project_B_RefactoredOrderService && ./run_tests.sh`
- **Full comparison**: `./run_all.sh`

Artifacts:
- `Project_*/results/pytest_results.xml` - per-project unit/integration reports.
- `Project_*/logs/pytest.log` - console transcripts.
- `results/results_pre.json` / `results/results_post.json` - baseline/refactored outputs per test case.
- `results/log_pre.txt` / `results/log_post.txt` - human-readable execution traces.
- `results/metrics.json` - accuracy, edge-case coverage, and regression counters.
- `compare_report.md` - narrative comparison plus table of per-test success/failure.

## Architecture Summaries
- **Baseline**: A single `OrderController` executes validation, inventory, discount, pricing, persistence, idempotency, and event logic inline. This mirrors the brittle structure described in the brief and is intentionally hard to extend.
- **Refactored**: `OrderApplicationService` orchestrates specialized services (validation, inventory, discount, pricing, repository, publisher). Each service has isolated tests, improving confidence for incremental changes.

## Common Pitfalls Addressed
- Coupling between validation and side effects made debugging impossible. The refactor isolates validation so failures don't mutate state.
- Duplicate discount logic is removed; `DiscountService` defines the source of truth for coupon rules.
- Mixed error handling becomes structured codes (`INVALID_USER`, `PRICE_MISMATCH`, etc.) that surface consistently in both implementations.
- Hidden vulnerabilities (non-string coupon inputs, nested metadata, inventory races) are codified as explicit test cases.

## Limitations
- Both projects rely on in-memory inventory/coupon tables instead of databases.
- Event publishing is mocked and does not integrate with a real message queue.
- Concurrency is simulated through sequential test payloads rather than threads or async processing.
- The repository does not model distributed idempotency tokens beyond a process-local dictionary.
