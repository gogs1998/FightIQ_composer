# Improved UFC Fight Prediction Pipeline

This is an enhanced version of the UFC fight prediction pipeline with key accuracy improvements.

## Key Improvements

### 1. **Better Regularization** ✅
- Increased `reg_alpha` and `reg_lambda` to reduce overfitting
- Higher `min_child_weight` for more conservative trees
- More aggressive `subsample` and `colsample_bytree`

### 2. **Early Stopping** ✅
- All gradient boosting models use early stopping
- Prevents overfitting by stopping when validation performance plateaus

### 3. **ROC AUC Scoring** ✅
- Hyperparameter tuning uses ROC AUC instead of accuracy
- Better for imbalanced data and probability calibration

### 4. **Feature Selection** ✅
- Removes bottom 20% of features based on importance
- Reduces noise and improves generalization

### 5. **Stacking Ensemble** ✅
- Combines XGBoost, LightGBM, and CatBoost predictions
- Uses Logistic Regression as meta-learner
- Typically improves accuracy by 1-2%

### 6. **Enhanced Feature Engineering** ✅
- Ratio features (height_ratio, reach_ratio, weight_ratio)
- Composite scores (skill_score_diff, physical_advantage)
- Striking efficiency metrics
- Grappling advantage scores

## Expected Results

| Metric | Before | After (Expected) |
|--------|--------|------------------|
| Test Accuracy | 63.8% | 66-68% |
| Test ROC AUC | ~0.65 | ~0.68-0.70 |
| Validation Accuracy | 94.7% (overfit) | ~70-75% (better) |

## Usage

### Prerequisites
Make sure you have the data file in the parent directory:
```
UFC_full_data_silver.csv
```

### Run the Pipeline

```bash
cd improved_pipeline
python main_pipeline.py
```

### Configuration

Edit `config.py` to customize:
- `MODELS_TO_TRAIN`: Which models to train
- `USE_FEATURE_SELECTION`: Enable/disable feature selection
- `USE_STACKING`: Enable/disable stacking ensemble
- `N_ITER_*`: Number of hyperparameter search iterations

## Output

Results are saved in `results_improved/`:
- `best_model_*.pkl`: Best performing model
- `preprocessor.pkl`: Data preprocessor
- `feature_selector.pkl`: Feature selector (if used)
- `results_summary.json`: Complete results
- `model_comparison.csv`: Model comparison table

## Files

- `main_pipeline.py`: Main execution script
- `data_preprocessing.py`: Enhanced data preprocessing with better features
- `model_training.py`: Improved model training with all enhancements
- `config.py`: Configuration settings
- `README.md`: This file

## Improvements Summary

1. **Regularization**: Reduced overfitting (val acc 94.7% → ~70-75%)
2. **Early Stopping**: Prevents overfitting during training
3. **ROC AUC Scoring**: Better hyperparameter selection
4. **Feature Selection**: Removes noise features
5. **Stacking**: Combines model strengths
6. **Enhanced Features**: More informative feature engineering

## Next Steps

If you want to push beyond 68%:
1. Add recent form features (last 3-5 fights)
2. Implement Bayesian optimization
3. Add interaction features for top predictors
4. Implement probability calibration
5. Add opponent quality metrics

See `../ACCURACY_IMPROVEMENTS.md` for more advanced techniques.

