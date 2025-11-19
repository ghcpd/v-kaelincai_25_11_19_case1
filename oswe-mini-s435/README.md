# Order Service Refactor Experiment

This workspace contains two projects:
- Project_A_BaselineOrderService: a monolithic legacy-style order creation implementation
- Project_B_RefactoredOrderService: a refactored modular implementation

Shared artifacts live under `shared/`.

To run all tests and generate a comparison report:
- Linux/macOS: `./run_all.sh`
- Windows PowerShell: use Git Bash or WSL or run the individual project scripts and python shared/compare_results.py

The compare report is written to `results/compare_report.md` and `results/results_compare.json` with per-test details.
