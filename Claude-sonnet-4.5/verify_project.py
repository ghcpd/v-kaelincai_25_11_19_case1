"""
Project Verification Script
Checks that all required files and components are in place
"""

import os
import json
from pathlib import Path

def check_file(filepath, description):
    """Check if a file exists"""
    if os.path.exists(filepath):
        size = os.path.getsize(filepath)
        print(f"✓ {description:50s} ({size:,} bytes)")
        return True
    else:
        print(f"✗ {description:50s} MISSING")
        return False

def check_directory(dirpath, description):
    """Check if a directory exists"""
    if os.path.isdir(dirpath):
        count = len(list(Path(dirpath).rglob('*.py')))
        print(f"✓ {description:50s} ({count} .py files)")
        return True
    else:
        print(f"✗ {description:50s} MISSING")
        return False

def main():
    print("="*80)
    print("PROJECT VERIFICATION")
    print("Checking all required files and components...")
    print("="*80)
    print()
    
    checks = []
    
    # Root files
    print("ROOT FILES:")
    checks.append(check_file("test_data_orders.json", "Shared test data"))
    checks.append(check_file("README.md", "Main README"))
    checks.append(check_file("QUICK_START.md", "Quick start guide"))
    checks.append(check_file("DELIVERABLES.md", "Deliverables manifest"))
    checks.append(check_file("run_all.sh", "Master test runner (bash)"))
    checks.append(check_file("run_all.ps1", "Master test runner (PowerShell)"))
    checks.append(check_file("generate_comparison_report.py", "Comparison report generator"))
    print()
    
    # Project A
    print("PROJECT A - BASELINE:")
    checks.append(check_directory("Project_A_BaselineOrderService", "Project A directory"))
    checks.append(check_file("Project_A_BaselineOrderService/order_controller.py", "Monolithic controller"))
    checks.append(check_file("Project_A_BaselineOrderService/run_integration_tests.py", "Integration test runner"))
    checks.append(check_file("Project_A_BaselineOrderService/requirements.txt", "Requirements"))
    checks.append(check_file("Project_A_BaselineOrderService/setup.sh", "Setup script"))
    checks.append(check_file("Project_A_BaselineOrderService/run_tests.sh", "Test runner"))
    checks.append(check_file("Project_A_BaselineOrderService/README.md", "Project A README"))
    checks.append(check_directory("Project_A_BaselineOrderService/tests", "Project A tests"))
    print()
    
    # Project B
    print("PROJECT B - REFACTORED:")
    checks.append(check_directory("Project_B_RefactoredOrderService", "Project B directory"))
    checks.append(check_file("Project_B_RefactoredOrderService/domain/models.py", "Domain models"))
    checks.append(check_file("Project_B_RefactoredOrderService/services/validation_service.py", "Validation service"))
    checks.append(check_file("Project_B_RefactoredOrderService/services/inventory_service.py", "Inventory service"))
    checks.append(check_file("Project_B_RefactoredOrderService/services/discount_service.py", "Discount service"))
    checks.append(check_file("Project_B_RefactoredOrderService/services/pricing_service.py", "Pricing service"))
    checks.append(check_file("Project_B_RefactoredOrderService/repository/order_repository.py", "Order repository"))
    checks.append(check_file("Project_B_RefactoredOrderService/infrastructure/event_publisher.py", "Event publisher"))
    checks.append(check_file("Project_B_RefactoredOrderService/application/order_service.py", "Application service"))
    checks.append(check_file("Project_B_RefactoredOrderService/run_integration_tests.py", "Integration test runner"))
    checks.append(check_file("Project_B_RefactoredOrderService/requirements.txt", "Requirements"))
    checks.append(check_file("Project_B_RefactoredOrderService/setup.sh", "Setup script"))
    checks.append(check_file("Project_B_RefactoredOrderService/run_tests.sh", "Test runner"))
    checks.append(check_file("Project_B_RefactoredOrderService/README.md", "Project B README"))
    checks.append(check_directory("Project_B_RefactoredOrderService/tests", "Project B tests"))
    print()
    
    # Project B unit tests
    print("PROJECT B UNIT TESTS:")
    checks.append(check_file("Project_B_RefactoredOrderService/tests/test_validation_service.py", "Validation tests"))
    checks.append(check_file("Project_B_RefactoredOrderService/tests/test_inventory_service.py", "Inventory tests"))
    checks.append(check_file("Project_B_RefactoredOrderService/tests/test_discount_service.py", "Discount tests"))
    checks.append(check_file("Project_B_RefactoredOrderService/tests/test_pricing_service.py", "Pricing tests"))
    checks.append(check_file("Project_B_RefactoredOrderService/tests/test_integration.py", "Integration tests"))
    print()
    
    # Package files
    print("PACKAGE STRUCTURE:")
    checks.append(check_file("Project_B_RefactoredOrderService/domain/__init__.py", "domain/__init__.py"))
    checks.append(check_file("Project_B_RefactoredOrderService/services/__init__.py", "services/__init__.py"))
    checks.append(check_file("Project_B_RefactoredOrderService/repository/__init__.py", "repository/__init__.py"))
    checks.append(check_file("Project_B_RefactoredOrderService/infrastructure/__init__.py", "infrastructure/__init__.py"))
    checks.append(check_file("Project_B_RefactoredOrderService/application/__init__.py", "application/__init__.py"))
    checks.append(check_file("Project_B_RefactoredOrderService/tests/__init__.py", "tests/__init__.py (B)"))
    checks.append(check_file("Project_A_BaselineOrderService/tests/__init__.py", "tests/__init__.py (A)"))
    print()
    
    # Test data validation
    print("TEST DATA VALIDATION:")
    try:
        with open("test_data_orders.json", 'r') as f:
            test_data = json.load(f)
            test_count = len(test_data)
            categories = set(tc['category'] for tc in test_data)
            print(f"✓ Test data contains {test_count} test cases")
            print(f"  Categories: {', '.join(sorted(categories))}")
            checks.append(True)
    except Exception as e:
        print(f"✗ Test data validation failed: {e}")
        checks.append(False)
    print()
    
    # Summary
    print("="*80)
    print("VERIFICATION SUMMARY")
    print("="*80)
    total = len(checks)
    passed = sum(checks)
    failed = total - passed
    
    print(f"Total checks: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print()
        print("✓ ALL CHECKS PASSED - Project is complete!")
        print()
        print("Next steps:")
        print("  1. Run tests: ./run_all.sh (Linux/Mac) or .\\run_all.ps1 (Windows)")
        print("  2. Review results in: results/")
        print("  3. Read comparison: compare_report.md")
    else:
        print()
        print(f"✗ {failed} check(s) failed - please review missing files")
    
    print("="*80)
    
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    exit(main())
