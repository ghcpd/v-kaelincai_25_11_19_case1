# Project A – Baseline Monolithic Order Service

Monolithic baseline with a single `create_order(payload)` entry point simulating a legacy `OrderController.createOrder()`.
All logic lives in `src/order_service.py` (validation, inventory, discount, pricing, persistence, event emission).

## Quickstart
- Unix: `bash setup.sh` (optional virtualenv) then `bash run_tests.sh`
- Windows: `./run_tests.ps1`

## Architecture Overview
- **Single module**: `src/order_service.py`
- **State**: global dicts (inventory, orders, idempotency map, events)
- **Flow**: inline validation → price/inventory checks → discount → pricing (shipping fee) → persistence → event append

## Tests
- Unit/integration: `tests/` -> run via `run_tests.sh|ps1`
- Integration harness: `run_integration.py` loads `../test_data_orders.json` and generates `results/results_pre.json`, `metrics.json`, `logs/log_pre.txt`

## Data
- `inventory_data.json`, `pricing_data.json`, `coupon_data.json`

## Known Limitations
- Heavy coupling; stateful globals complicate concurrency
- Error handling is coarse; internal errors return `INTERNAL_ERROR`
- No strict schema separation; validation and business logic interleave

## Common Pitfalls (Legacy)
- Duplicated logic across branches; hard to add new discounts
- Inventory/price validation intertwined; hard to debug which stage failed
- Minimal unit tests; regression risk
