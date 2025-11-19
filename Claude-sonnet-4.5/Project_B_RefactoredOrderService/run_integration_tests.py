"""
Main test runner for Project B - executes tests from test_data_orders.json
Compares actual results against expected outcomes
"""

import json
import sys
import os
from typing import Dict, Any, List
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from application.order_service import create_order_service


def load_test_data(file_path: str) -> List[Dict[str, Any]]:
    """Load test cases from JSON file"""
    with open(file_path, 'r') as f:
        return json.load(f)


def run_test_case(order_service, test_case: Dict[str, Any]) -> Dict[str, Any]:
    """Execute a single test case and return result"""
    test_id = test_case['test_id']
    category = test_case['category']
    description = test_case['description']
    input_data = test_case['input']
    expected_b = test_case['expected_project_b']
    
    print(f"\n{'='*80}")
    print(f"Running: {test_id}")
    print(f"Category: {category}")
    print(f"Description: {description}")
    print(f"{'='*80}")
    
    try:
        # Execute order creation
        actual_output = order_service.create_order(input_data)
        
        # Compare with expected
        passed = True
        differences = []
        
        if actual_output.get("status") != expected_b.get("status"):
            passed = False
            differences.append(f"Status mismatch: expected {expected_b.get('status')}, got {actual_output.get('status')}")
        
        if expected_b.get("status") == "SUCCESS":
            if actual_output.get("total_amount") != expected_b.get("total_amount"):
                passed = False
                differences.append(f"Total amount mismatch: expected {expected_b.get('total_amount')}, got {actual_output.get('total_amount')}")
            
            if actual_output.get("discount_amount") != expected_b.get("discount_amount"):
                passed = False
                differences.append(f"Discount amount mismatch: expected {expected_b.get('discount_amount')}, got {actual_output.get('discount_amount')}")
            
            if actual_output.get("payable_amount") != expected_b.get("payable_amount"):
                passed = False
                differences.append(f"Payable amount mismatch: expected {expected_b.get('payable_amount')}, got {actual_output.get('payable_amount')}")
            
            # Verify order_id is present
            if not actual_output.get("order_id"):
                passed = False
                differences.append("Missing order_id in success response")
        
        elif expected_b.get("status") == "FAILED":
            if actual_output.get("failure_reason") != expected_b.get("failure_reason"):
                passed = False
                differences.append(f"Failure reason mismatch: expected {expected_b.get('failure_reason')}, got {actual_output.get('failure_reason')}")
        
        result = {
            "test_id": test_id,
            "category": category,
            "description": description,
            "input": input_data,
            "expected_output": expected_b,
            "actual_output": actual_output,
            "passed": passed,
            "differences": differences,
            "exception": None
        }
        
        status_symbol = "✓" if passed else "✗"
        print(f"{status_symbol} Test {'PASSED' if passed else 'FAILED'}")
        if differences:
            print("Differences:")
            for diff in differences:
                print(f"  - {diff}")
        
        return result
        
    except Exception as e:
        print(f"✗ Test FAILED with exception: {str(e)}")
        result = {
            "test_id": test_id,
            "category": category,
            "description": description,
            "input": input_data,
            "expected_output": expected_b,
            "actual_output": None,
            "passed": False,
            "differences": [],
            "exception": str(e)
        }
        return result


def calculate_metrics(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate evaluation metrics from test results"""
    total_tests = len(results)
    passed_tests = sum(1 for r in results if r['passed'])
    failed_tests = total_tests - passed_tests
    
    # Category breakdown
    categories = {}
    for result in results:
        cat = result['category']
        if cat not in categories:
            categories[cat] = {"total": 0, "passed": 0}
        categories[cat]["total"] += 1
        if result['passed']:
            categories[cat]["passed"] += 1
    
    # Calculate percentages
    accuracy = (passed_tests / total_tests * 100) if total_tests > 0 else 0
    
    metrics = {
        "project": "Project_B_Refactored",
        "timestamp": datetime.now().isoformat(),
        "total_tests": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": failed_tests,
        "accuracy_percentage": round(accuracy, 2),
        "category_breakdown": {
            cat: {
                "total": data["total"],
                "passed": data["passed"],
                "accuracy": round((data["passed"] / data["total"] * 100), 2) if data["total"] > 0 else 0
            }
            for cat, data in categories.items()
        }
    }
    
    return metrics


def main():
    """Main test execution"""
    print("="*80)
    print("PROJECT B - REFACTORED MODULAR ORDER SERVICE")
    print("Running automated test suite")
    print("="*80)
    
    # Create results directory
    results_dir = os.path.join(os.path.dirname(__file__), 'results')
    os.makedirs(results_dir, exist_ok=True)
    
    # Load test data
    test_data_path = os.path.join(os.path.dirname(__file__), '..', 'test_data_orders.json')
    if not os.path.exists(test_data_path):
        print(f"ERROR: Test data file not found: {test_data_path}")
        sys.exit(1)
    
    test_cases = load_test_data(test_data_path)
    print(f"\nLoaded {len(test_cases)} test cases")
    
    # Create order service instance
    order_service = create_order_service()
    
    # Run all test cases
    results = []
    for test_case in test_cases:
        result = run_test_case(order_service, test_case)
        results.append(result)
    
    # Calculate metrics
    metrics = calculate_metrics(results)
    
    # Save results
    results_file = os.path.join(results_dir, 'results_post.json')
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\n✓ Detailed results saved to: {results_file}")
    
    # Save metrics
    metrics_file = os.path.join(results_dir, 'metrics_post.json')
    with open(metrics_file, 'w') as f:
        json.dump(metrics, f, indent=2)
    print(f"✓ Metrics saved to: {metrics_file}")
    
    # Generate summary log
    log_file = os.path.join(results_dir, 'log_post.txt')
    with open(log_file, 'w') as f:
        f.write("="*80 + "\n")
        f.write("PROJECT B - REFACTORED MODULAR ORDER SERVICE\n")
        f.write("Test Execution Summary\n")
        f.write("="*80 + "\n\n")
        f.write(f"Timestamp: {metrics['timestamp']}\n")
        f.write(f"Total Tests: {metrics['total_tests']}\n")
        f.write(f"Passed: {metrics['passed_tests']}\n")
        f.write(f"Failed: {metrics['failed_tests']}\n")
        f.write(f"Accuracy: {metrics['accuracy_percentage']}%\n\n")
        
        f.write("Category Breakdown:\n")
        f.write("-"*80 + "\n")
        for cat, data in metrics['category_breakdown'].items():
            f.write(f"{cat:25s} {data['passed']:3d}/{data['total']:3d} ({data['accuracy']:6.2f}%)\n")
        
        f.write("\n" + "="*80 + "\n")
        f.write("Failed Tests:\n")
        f.write("="*80 + "\n")
        for result in results:
            if not result['passed']:
                f.write(f"\n{result['test_id']}: {result['description']}\n")
                if result['exception']:
                    f.write(f"  Exception: {result['exception']}\n")
                for diff in result['differences']:
                    f.write(f"  - {diff}\n")
    
    print(f"✓ Execution log saved to: {log_file}")
    
    # Print summary
    print("\n" + "="*80)
    print("TEST EXECUTION SUMMARY")
    print("="*80)
    print(f"Total Tests: {metrics['total_tests']}")
    print(f"Passed: {metrics['passed_tests']}")
    print(f"Failed: {metrics['failed_tests']}")
    print(f"Accuracy: {metrics['accuracy_percentage']}%")
    print("\nCategory Breakdown:")
    for cat, data in metrics['category_breakdown'].items():
        print(f"  {cat:25s} {data['passed']:3d}/{data['total']:3d} ({data['accuracy']:6.2f}%)")
    print("="*80)
    
    # Exit with error code if tests failed
    if metrics['failed_tests'] > 0:
        print(f"\n⚠ {metrics['failed_tests']} test(s) failed")
        sys.exit(1)
    else:
        print("\n✓ All tests passed!")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
