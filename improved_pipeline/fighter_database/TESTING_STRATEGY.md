# Comprehensive Testing Strategy for FightIQ

## Codex's Testing Approach - Validated ✅

The suggested testing strategy is **excellent** and follows industry best practices. Here's how we'll implement it:

## 1. Data Ingestion QA (Schema + Source Validation)

### Implementation Plan

```python
# tests/test_data_ingestion.py
- Schema validation (all required fields present)
- Source checks (data freshness, completeness)
- Timestamp validation (no future dates, chronological order)
- Weight class validation (known values only)
- Betting odds validation (within reasonable ranges)
- Duplicate detection (same fight, same fighters, same date)
- Missing bout detection (gaps in event sequences)
```

**Test Coverage:**
- ✅ Every field has correct type
- ✅ No nulls in required fields
- ✅ Dates are valid and chronological
- ✅ Weight classes match UFC standards
- ✅ Odds are between 1.01 and 100.0
- ✅ No duplicate fights
- ✅ Event completeness checks

## 2. Feature Engineering Tests (Unit Tests with Golden Fixtures)

### Implementation Plan

```python
# tests/test_feature_engineering.py
- ELO calculation (known inputs → known outputs)
- Strike differential (f1_slpm - f2_slpm)
- Reach advantage (f1_reach - f2_reach)
- Win percentage calculation
- Age difference
- Takedown rate differences
- All interaction features (win_pct_x_odds, etc.)
- Polynomial features (squared, cubed)
```

**Golden Fixtures:**
- Small, hand-validated datasets
- Known expected outputs
- Tests fail if transformations change

## 3. Label Integrity Tests

### Implementation Plan

```python
# tests/test_label_integrity.py
- Winner matches outcome column
- Loser is the other fighter
- Draws handled correctly (label = -1 or special class)
- No contests handled correctly
- Historical regression tests (known fights)
- Label consistency across all fights
```

**Regression Fixtures:**
- Famous fights with known outcomes
- Edge cases (draws, NCs, DQs)
- Tests catch mislabeled historical data

## 4. Model Training Determinism

### Implementation Plan

```python
# tests/test_training_determinism.py
- Fixed random seeds (all libraries)
- Feature set hash logging
- Same data → same metrics (within tolerance)
- Config drift detection
- Model artifact versioning
- Training window tracking
```

**Checks:**
- Same config + same data = same results
- Feature hash changes trigger warnings
- Model version includes feature hash

## 5. Evaluation Guardrails

### Implementation Plan

```python
# tests/test_evaluation.py
- Precision/recall calculation correctness
- Betting ROI calculation
- Calibration tests (predicted vs actual)
- AUC calculation validation
- CI thresholds (fail if AUC < 0.65)
- Edge detection (fail if edge < 0.05)
```

**Guardrails:**
- Minimum AUC: 0.65
- Minimum edge: 5%
- Maximum calibration error: 0.1

## 6. Pipeline Integration Tests

### Implementation Plan

```python
# tests/test_pipeline_integration.py
- End-to-end CLI test
- Small card ingestion → model artifact
- Output existence checks
- Metadata validation (version, window, accuracy)
- Model loading/saving
- Preprocessor consistency
```

**Smoke Tests:**
- Full pipeline on 10-fight dataset
- Verify all outputs exist
- Verify metadata correct

## 7. Monitoring Hooks

### Implementation Plan

```python
# tests/test_monitoring.py
- Fallback logging (heuristic triggers)
- Cold-start warnings (new fighters)
- Extrapolation detection
- Warning propagation (CLI/dashboard)
- Alert thresholds
```

**Monitoring:**
- Log when model uses fallbacks
- Alert on cold-start predictions
- Track prediction confidence distribution

## Test Structure

```
tests/
├── unit/
│   ├── test_data_ingestion.py
│   ├── test_feature_engineering.py
│   ├── test_label_integrity.py
│   ├── test_model_training.py
│   └── test_evaluation.py
├── integration/
│   ├── test_pipeline_integration.py
│   ├── test_database_operations.py
│   └── test_api_endpoints.py
├── fixtures/
│   ├── golden_datasets/
│   ├── regression_fights/
│   └── test_models/
└── e2e/
    ├── test_full_pipeline.py
    └── test_prediction_workflow.py
```

## Running Tests

```bash
# All tests
pytest tests/ -v

# Specific category
pytest tests/unit/ -v
pytest tests/integration/ -v
pytest tests/e2e/ -v

# With coverage
pytest tests/ --cov=. --cov-report=html

# CI mode (fail fast)
pytest tests/ -x --tb=short
```

## CI/CD Integration

```yaml
# .github/workflows/tests.yml
- Run unit tests
- Run integration tests
- Check coverage (min 80%)
- Validate model metrics
- Check data integrity
- Deploy if all pass
```

