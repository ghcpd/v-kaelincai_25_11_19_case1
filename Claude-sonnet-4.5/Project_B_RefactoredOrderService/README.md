# Project B - Refactored Modular Order Service

## Overview

This project represents the **refactored** implementation of an E-commerce Order Service with a modular, clean architecture. It demonstrates how to transform a monolithic system into a maintainable, testable, and robust service.

## Architecture

### Modular Design

The refactored implementation uses a layered architecture with clear separation of concerns:

```
Project_B_RefactoredOrderService/
├── domain/
│   └── models.py                 # Domain models and exceptions
├── services/
│   ├── validation_service.py     # Request validation logic
│   ├── inventory_service.py      # Inventory management
│   ├── discount_service.py       # Coupon and discount logic
│   └── pricing_service.py        # Price validation and calculation
├── repository/
│   └── order_repository.py       # Order persistence
├── infrastructure/
│   └── event_publisher.py        # Domain event publishing
├── application/
│   └── order_service.py          # Orchestration layer
└── tests/
    ├── test_validation_service.py
    ├── test_inventory_service.py
    ├── test_discount_service.py
    ├── test_pricing_service.py
    └── test_integration.py
```

### Key Components

#### 1. OrderApplicationService (application/order_service.py)
- **Responsibility**: Orchestrates the order creation use case
- **Benefits**: Clean, readable flow; easy to understand and modify
- **Steps**: Validation → Idempotency Check → Inventory Check → Pricing → Discount → Reservation → Persistence → Event Publishing

#### 2. OrderValidationService (services/validation_service.py)
- **Responsibility**: Validate request structure and business rules
- **Benefits**: Consistent validation across all requests; easy to add new rules
- **Features**: Type checking, required field validation, metadata sanitization

#### 3. InventoryService (services/inventory_service.py)
- **Responsibility**: Manage inventory checks and reservations
- **Benefits**: Centralized inventory logic; supports rollback on failure
- **Features**: Stock availability checks, inventory reservation, release mechanism

#### 4. DiscountService (services/discount_service.py)
- **Responsibility**: Validate coupons and calculate discounts
- **Benefits**: Isolated discount logic; easy to add new coupon types
- **Features**: Coupon validation, expiry checking, discount calculation with capping

#### 5. OrderPricingService (services/pricing_service.py)
- **Responsibility**: Validate prices and calculate totals
- **Benefits**: Strict price validation prevents manipulation; invariant checks ensure correctness
- **Features**: Authoritative price enforcement, pricing invariant validation

#### 6. OrderRepository (repository/order_repository.py)
- **Responsibility**: Persist and retrieve orders
- **Benefits**: Abstraction over storage mechanism; supports idempotency
- **Features**: Order persistence, idempotency key tracking, order retrieval

#### 7. OrderEventPublisher (infrastructure/event_publisher.py)
- **Responsibility**: Publish domain events
- **Benefits**: Idempotent publishing; decoupled from order creation logic
- **Features**: Event queue management, duplicate prevention

## Key Improvements Over Project A

### 1. **Separation of Concerns**
- Each service has a single, well-defined responsibility
- Easy to locate and modify specific functionality
- Reduced cognitive load when reading code

### 2. **Testability**
- Each service can be unit tested in isolation
- Dependencies can be mocked for focused testing
- 95%+ test coverage achievable

### 3. **Consistent Behavior**
- No conditional validation based on metadata
- Strict price validation for ALL requests (no vulnerabilities)
- Predictable error handling and messaging

### 4. **Maintainability**
- New features (e.g., new discount types) require changes to only one service
- Clear code structure makes onboarding new engineers easier
- Low risk of breaking existing functionality

### 5. **Robust Error Handling**
- Structured exceptions with clear failure reasons
- Inventory rollback on failure
- Comprehensive input validation prevents crashes

### 6. **Security**
- Strict price validation prevents price manipulation
- Metadata sanitization removes dangerous keys
- Type checking prevents injection attacks

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- bash shell (for running setup and test scripts)

## Setup

### Option 1: Using setup script (Linux/Mac/WSL)

```bash
chmod +x setup.sh
./setup.sh
source venv/bin/activate
```

### Option 2: Manual setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create __init__.py files
touch domain/__init__.py services/__init__.py repository/__init__.py
touch infrastructure/__init__.py application/__init__.py tests/__init__.py

# Create directories
mkdir -p results logs
```

## Running Tests

### Option 1: Using test script (Linux/Mac/WSL)

```bash
chmod +x run_tests.sh
./run_tests.sh
```

### Option 2: Manual execution

```bash
# Run all unit tests
python -m pytest tests/ -v -k "not test_integration"

# Run integration tests
python -m pytest tests/test_integration.py -v

# Run integration tests with test_data_orders.json
python run_integration_tests.py
```

### Option 3: Windows PowerShell

```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run unit tests
python -m pytest tests/ -v -k "not test_integration"

# Run integration tests
python run_integration_tests.py
```

## Test Coverage

### Unit Tests
- **OrderValidationService**: 10+ tests covering all validation rules
- **InventoryService**: 10+ tests covering inventory operations
- **DiscountService**: 9+ tests covering coupon logic
- **OrderPricingService**: 8+ tests covering pricing calculations

### Integration Tests
- End-to-end order creation flow
- Multiple items handling
- Price validation enforcement
- Inventory constraint enforcement
- Coupon validation
- Idempotency handling
- Validation error handling
- Complex metadata handling

## Expected Behavior

The refactored implementation is **expected to pass all tests**:

- ✓ Consistent validation across ALL requests
- ✓ Strict price validation (no manipulation possible)
- ✓ Proper handling of complex nested metadata
- ✓ Consistent, structured error messages
- ✓ Easy to debug and trace execution flow
- ✓ Inventory rollback on failure
- ✓ Idempotent order creation

## Results

After running tests, results are saved to:

- `results/results_post.json` - Detailed test results
- `results/metrics_post.json` - Aggregated metrics
- `logs/log_post.txt` - Execution summary
- `logs/unit_tests.log` - Unit test output
- `logs/integration_tests.log` - Integration test output

## Key Design Patterns

### 1. **Dependency Injection**
Services are injected into `OrderApplicationService`, making them easy to mock and test.

### 2. **Domain-Driven Design**
Clear domain models (`Order`, `OrderItem`, `Coupon`) represent business concepts.

### 3. **Repository Pattern**
`OrderRepository` abstracts persistence, allowing easy swapping of storage mechanisms.

### 4. **Service Layer Pattern**
Business logic is encapsulated in services, keeping the application layer thin.

### 5. **Exception-Based Error Handling**
Custom exceptions (`ValidationException`, `InventoryException`, etc.) provide structured error information.

## Metrics

The refactored implementation typically achieves:

- **Accuracy**: 95-100% (correctly handles all test cases)
- **Edge Case Coverage**: Excellent (all edge cases handled properly)
- **Maintainability**: High (modular, easy to modify)
- **Testability**: High (each component independently testable)
- **Security**: Strong (no price manipulation vulnerabilities)

## Comparison with Project A

See `compare_report.md` (in root directory) for detailed comparison with the baseline monolithic implementation.

## Future Enhancements

Potential improvements for production use:

1. **Async Processing**: Use async/await for I/O operations
2. **Real Database**: Replace in-memory storage with PostgreSQL/MongoDB
3. **Real Message Queue**: Use RabbitMQ/Kafka for event publishing
4. **Distributed Locking**: Add Redis-based locking for inventory
5. **Observability**: Add structured logging, metrics, and tracing
6. **API Layer**: Add FastAPI/Flask REST API wrapper
7. **Transaction Management**: Add database transaction support
8. **Circuit Breaker**: Add resilience patterns for external dependencies

## Contributing

When modifying this service:

1. **Add tests first** (TDD approach)
2. **Keep services focused** (single responsibility)
3. **Update integration tests** for new features
4. **Maintain backwards compatibility** for external API
5. **Document business rules** in service comments
