# Project B - Refactored Modular Order Service

## Overview
This project exposes the same order creation API contract as the baseline while refactoring the implementation into discrete, testable services. The orchestration lives inside `OrderApplicationService`, which coordinates validation, inventory guards, coupon logic, pricing, persistence, and event publication through explicit component boundaries.

## Architecture Summary
- `order_application_service.py` - orchestrates the flow and exposes `create_order`.
- `services/validation.py` - structural validation and business rule enforcement.
- `services/inventory.py` - stock verification, price guarding, reservation, and commit handling.
- `services/discount.py` - coupon lookup with percentage/amount/shipping rules and capping.
- `services/pricing.py` - computes shipping fees and payable amount invariants.
- `services/repository.py` - persistence abstraction with idempotent reference cache.
- `services/events.py` - mock publisher ensuring events only fire on successful persistence.
- `tests/` - unit tests per service plus an integration suite that replays all shared scenarios from `test_data_orders.json`.

## Setup & Execution
```bash
cd Project_B_RefactoredOrderService
./setup.sh
./run_tests.sh
```
The setup script provisions a dedicated virtual environment. The test runner executes unit and integration suites, exporting JUnit reports to `results/pytest_results.xml` and streaming logs to `logs/pytest.log`.

## Testing Strategy
- **Unit tests** verify each service in isolation: validation error codes, inventory guardrails, discount edge cases, pricing invariants, repository idempotency, and event publishing behavior.
- **Integration tests** load every entry in the shared `test_data_orders.json` file and assert that the orchestrated flow returns the expected response per payload (including multi-step scenarios such as idempotent retries and simulated inventory contention).

## Key Improvements Over Baseline
- Deterministic, well-named error boundaries greatly reduce debugging time.
- Idempotency is handled within the repository rather than spread across the controller.
- Inventory reservations are computed before persistence commits occur, preventing partial mutations.
- Discount and pricing logic can be extended independently (e.g., to add new coupon types) without editing the orchestrator.

## Limitations
- Persistence is still in-memory and does not represent transactional guarantees you would expect from a database.
- Event publishing is a simple log for observability; replace with a message bus for production.
- Inventory and coupon tables remain static snapshots for deterministic testing.
