# Project A: Baseline Monolithic Order Service

This folder contains a monolithic implementation of an Order Service for evaluation.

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
- order_service.py: Monolithic create_order implementation
- data.py: in-memory inventory, prices, coupons
- repository.py: in-memory repository
- event_publisher.py: mock publisher and logs
- tests/: pytest unit and integration tests
- run_tests.sh: runs all tests and creates results in results/

This baseline intentionally mixes responsibilities inside a single function to emulate legacy code. Tests are used to compare behavior against the refactored Project B.
