# Project A - Baseline Monolithic Order Service

## Overview
This project simulates the legacy OrderController.createOrder() implementation. The controller contains all validation, inventory, pricing, discount, persistence, and event publication logic inline, which makes the code difficult to maintain and reason about.

## Architecture Snapshot
- order_controller.py - single-file controller with hard-coded inventory/coupon tables, price calculation, event-style state mutation, and idempotency cache.
- 	ests/test_order_controller.py - regression-style tests that exercise critical happy-path and failure-path flows using the shared 	est_data_orders.json cases.
- logs/, esults/ - populated by un_tests.sh with Pytest logs and reports.

## Setup & Execution
`ash
cd Project_A_BaselineOrderService
./setup.sh
./run_tests.sh
`
The setup script provisions a local virtual environment and installs pytest. The test runner executes all unit/integration tests, captures a JUnit XML report under esults/pytest_results.xml, and mirrors console logs into logs/pytest.log.

## Order API Contract
- Request: {"action": "create_order", "user_id": ..., "items": [...], "coupon_code": optional, "shipping_address": ..., "metadata": {...}}
- Response: identical contract to the refactored project. Successful responses contain totals, discount, payable amount, per-item final prices, and order_id. Failures return status="FAILED" with ailure_reason enumerations.

## Test Case Coverage
All tests load structured payloads from the root-level 	est_data_orders.json to ensure shared expectations between the baseline and refactored implementations:
1. **normal_valid_coupon** - verifies that the monolith still computes totals and discounts correctly for the canonical happy path.
2. **boundary_minimal_no_coupon** - ensures shipping fees are added for small carts instead of double-charged.
3. **invalid_missing_user** - confirms inline validation guards remain intact.
4. **price_mismatch_case** - asserts that the controller rejects tampered client prices.
5. **parallel_inventory_pressure** - demonstrates the brittle inventory mutation logic when back-to-back calls compete for scarce SKUs.
6. **idempotent_repeat** - validates that deduplication relies on cached responses inside the monolithic controller.

Additional cases in 	est_data_orders.json are executed via the shared comparison harness (see un_all.sh).

## Known Pitfalls
- Minimal separation of concerns; even minor tweaks risk unintended logic changes.
- Inventory, coupon, and validation logic are entangled, making targeted unit testing difficult.
- Error handling is brittle and relies on return codes rather than structured exceptions.
- Metadata handling remains fragile; deeply nested payloads still flow through the gigantic controller.

## Limitations
- Persistence and event publication are simulated through in-memory mutations rather than durable stores or real queues.
- Inventory and coupon tables are static snapshots and do not mimic eventual consistency.
- Idempotency relies on a simple in-memory cache, which would not scale horizontally in production.
