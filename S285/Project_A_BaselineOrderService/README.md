# Project A - Baseline Monolithic Order Service

This is a minimal monolithic simulation of an order creation controller with inline logic for validation, inventory checks, discounts, pricing, persistence, and event publishing.

Setup:
- Create a Python virtualenv and install requirements: `python -m venv venv; .\venv\Scripts\Activate.ps1; pip install -r requirements.txt`
- Run tests: `./run_tests.sh`

Behavior:
- `app.create_order(payload)` implements the monolithic create order flow and modifies an in-memory inventory.
