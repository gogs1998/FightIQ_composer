# Quick Start Guide

## Step 1: Verify Data File Location

Make sure `UFC_full_data_silver.csv` is in the parent directory:
```
FightIQ Composer/
├── UFC_full_data_silver.csv  ← Should be here
└── improved_pipeline/
    ├── main_pipeline.py
    └── ...
```

## Step 2: Run the Pipeline

```bash
cd improved_pipeline
python main_pipeline.py
```

## Step 3: Check Results

Results will be saved in `results_improved/`:
- `model_comparison.csv` - Quick comparison of all models
- `results_summary.json` - Detailed results
- `best_model_*.pkl` - Best model for predictions

## What to Expect

The pipeline will:
1. Load and preprocess data (~30 seconds)
2. Train models with hyperparameter tuning (~10-30 minutes depending on iterations)
3. Create stacking ensemble (~1 minute)
4. Evaluate on test set (~1 minute)
5. Save results (~10 seconds)

**Total time**: ~15-35 minutes

## Key Differences from Original Pipeline

| Feature | Original | Improved |
|---------|----------|----------|
| Regularization | Basic | Enhanced (reduces overfitting) |
| Early Stopping | ❌ | ✅ |
| Scoring Metric | Accuracy | ROC AUC |
| Feature Selection | ❌ | ✅ (removes bottom 20%) |
| Stacking | ❌ | ✅ |
| Expected Accuracy | 63.8% | 66-68% |

## Troubleshooting

### Error: File not found
- Make sure `UFC_full_data_silver.csv` is in the parent directory
- Or update `DATA_PATH` in `config.py`

### Out of Memory
- Reduce `N_ITER_*` values in `config.py`
- Remove models from `MODELS_TO_TRAIN`

### Slow Training
- Reduce `N_ITER_*` values (e.g., from 30 to 20)
- Remove `catboost` from `MODELS_TO_TRAIN` (it's the slowest)

## Configuration Tips

### For Faster Training (Lower Accuracy)
```python
MODELS_TO_TRAIN = ['xgboost', 'lightgbm']  # Remove catboost
N_ITER_XGBOOST = 20
N_ITER_LIGHTGBM = 20
```

### For Best Accuracy (Slower)
```python
MODELS_TO_TRAIN = ['xgboost', 'lightgbm', 'catboost']
N_ITER_XGBOOST = 50
N_ITER_LIGHTGBM = 50
N_ITER_CATBOOST = 50
```

### Disable Feature Selection (More Features)
```python
USE_FEATURE_SELECTION = False
```

### Disable Stacking (Faster, Lower Accuracy)
```python
USE_STACKING = False
```

## Expected Output

You should see output like:
```
================================================================================
IMPROVED UFC FIGHT PREDICTION PIPELINE
================================================================================
Started at: 2025-11-13 14:46:00

STEP 1: DATA PREPROPROCESSING
...
STEP 2: MODEL TRAINING (WITH IMPROVEMENTS)
...
STEP 3: MODEL EVALUATION
...
BEST MODEL: STACKING
Test Accuracy: 0.6680
Test ROC AUC:  0.6920
...
```

## Next Steps

After running:
1. Check `results_improved/model_comparison.csv` for model performance
2. Review `results_improved/results_summary.json` for detailed metrics
3. Compare with original pipeline results
4. Try adjusting hyperparameters in `config.py` for further improvements

