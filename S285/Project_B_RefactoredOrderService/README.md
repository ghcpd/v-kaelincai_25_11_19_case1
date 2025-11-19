# Project B - Refactored Modular Order Service

This project implements a refactored order creation service with modular components for validation, inventory, discount, pricing, repository, and event publishing.

Setup & Test:
- Create a virtualenv and install requirements.
- Run tests: `./run_tests.sh`

Architecture:
- `OrderApplicationService` orchestrates the order creation use case.
- `services/validation.py` - input validation.
- `services/inventory.py` - inventory checks and reservation.
- `services/discount.py` - coupon handling.
- `services/pricing.py` - per-item pricing and totals.
- `services/repository.py` - in-memory persistence abstraction.
- `services/events.py` - mock event publisher.
