# Modular Order Service Refactor (Projects A & B)

This repository contains two projects:
- **Project_A_BaselineOrderService** (monolithic baseline)
- **Project_B_RefactoredOrderService** (modular refactor)

Shared artifacts:
- `test_data_orders.json`: ≥12 structured test cases (normal, boundary, invalid/malformed, idempotency, complex metadata)
- `run_all.sh` / `run_all.ps1`: run both projects' tests and generate comparison results
- `compare_results.py`: aggregates `results_pre.json` and `results_post.json` into `results/compare_report.md`

## Run Everything
- Unix: `bash run_all.sh`
- Windows: `./run_all.ps1`

Outputs land in each project's `results/` and aggregated in root `results/`.

> See each project's `README.md` for architecture and usage details.
