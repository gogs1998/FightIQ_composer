# FightIQ Test Suite

## Running Tests

```bash
# All tests
pytest

# Specific category
pytest tests/unit/
pytest tests/integration/
pytest tests/e2e/

# With coverage
pytest --cov=. --cov-report=html

# Specific test
pytest tests/unit/test_data_ingestion.py::TestDataIngestion::test_schema_validation
```

## Test Structure

- **Unit Tests**: Fast, isolated tests for individual functions
- **Integration Tests**: Test component interactions
- **E2E Tests**: Full pipeline tests

## Coverage Goals

- **Minimum**: 80% coverage
- **Target**: 90% coverage
- **Critical paths**: 100% coverage

## CI/CD

Tests run automatically on:
- Pull requests
- Before merges
- Nightly builds

## Test Data

Test fixtures are in `tests/fixtures/`:
- `golden_datasets/` - Known good data
- `regression_fights/` - Historical fights for regression
- `test_models/` - Pre-trained test models

