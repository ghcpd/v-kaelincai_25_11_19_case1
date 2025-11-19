# Project B – Refactored Modular Order Service

Modular, testable implementation with explicit services:
- `OrderValidationService` (`src/order_service/validation.py`)
- `CatalogService` (`catalog.py`)
- `InventoryService` (`inventory.py`)
- `DiscountService` (`discount.py`)
- `OrderPricingService` (`pricing.py`)
- `OrderRepository` (`repository.py`)
- `OrderEventPublisher` (`events.py`)
- `OrderApplicationService` (`application.py`)

Entrypoint: `src/order_service_app.py` exposes `create_order(payload)` and `reset_state()` while wiring dependencies.

## Quickstart
- Unix: `bash setup.sh` then `bash run_tests.sh`
- Windows: `./run_tests.ps1`

## Tests
- Unit tests per service: `tests/unit/*`
- Integration: `tests/integration/test_application_flow.py`
- Integration harness: `run_integration.py` reads `../test_data_orders.json`, writes `results/results_post.json`, `metrics.json`, `logs/log_post.txt`

## Data
- `inventory_data.json`, `pricing_data.json`, `coupon_data.json`

## Design Benefits
- Clear separation of concerns and error codes
- Idempotency handled via repository before inventory reservation
- Mock-friendly services for unit tests

## Pitfalls Addressed
- Inconsistent validation and error handling
- Tight coupling of inventory/pricing with controller logic
- Difficulty tracing failures: each service can be tested and mocked

## Limitations
- In-memory repository/event publisher; no transactional guarantees
- Simplified shipping/discount rules; extend as needed
- Pydantic v2 warnings (validators) kept for brevity; migrate to `field_validator` for production
