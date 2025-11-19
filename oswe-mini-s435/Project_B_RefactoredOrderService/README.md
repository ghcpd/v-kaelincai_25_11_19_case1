# Project B: Refactored Modular Order Service

This folder contains a refactored, modular implementation of the Order Service.

How to run tests:
- macOS/Linux:
  - ./setup.sh
  - ./run_tests.sh
- Windows (PowerShell):
  - python -m venv venv
  - venv\Scripts\Activate.ps1
  - pip install -r requirements.txt
  - ./run_tests.sh

Files of interest:
- application.py: orchestrates validation, pricing, inventory, discounts, persistence, and events
- validation.py, pricing.py, discount.py, inventory.py: modular services
- repository.py: in-memory repository supporting idempotency
- event_publisher.py: mock, idempotent event publisher
- tests/: unit and integration tests
- run_tests.sh: runs all tests and creates results in results/

This project isolates responsibilities to individual services, enabling easier testing and maintenance.
