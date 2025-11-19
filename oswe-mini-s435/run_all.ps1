# PowerShell version of run_all
if (Test-Path results) { Remove-Item -Recurse -Force results }
New-Item -ItemType Directory -Path results

# Run Project A tests
Push-Location Project_A_BaselineOrderService
bash run_tests.sh
Pop-Location
Copy-Item -Path Project_A_BaselineOrderService\results -Destination results\pre -Recurse -Force

# Run Project B tests
Push-Location Project_B_RefactoredOrderService
bash run_tests.sh
Pop-Location
Copy-Item -Path Project_B_RefactoredOrderService\results -Destination results\post -Recurse -Force

# Run comparison
python shared/compare_results.py
