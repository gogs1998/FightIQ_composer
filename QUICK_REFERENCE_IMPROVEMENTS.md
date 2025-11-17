# Quick Reference: Accuracy Improvements

## Top 5 Quick Wins (Implement First)

### 1. **Better Regularization** ⭐⭐⭐
**Impact**: +1-3% | **Difficulty**: Easy

**Problem**: Validation accuracy (94.7%) >> Test accuracy (63.8%) = Overfitting

**Solution**: Increase regularization parameters:
```python
# In model_training.py, update param_grids:
'reg_alpha': [0.5, 1.0, 2.0],  # L1 regularization (was [0, 0.1, 0.5])
'reg_lambda': [2.0, 3.0, 5.0],  # L2 regularization (was [1, 1.5, 2])
'min_child_weight': [3, 5, 7],  # Higher = more conservative (was [1, 3, 5])
'max_depth': [3, 4, 5],  # Shallower trees (was [3, 4, 5, 6, 7])
'subsample': [0.7, 0.8, 0.9],  # More aggressive (was [0.8, 0.9, 1.0])
```

### 2. **Early Stopping** ⭐⭐⭐
**Impact**: +0.5-1% | **Difficulty**: Easy

**Solution**: Add early stopping to all gradient boosting models:
```python
# XGBoost
model.fit(X_train, y_train, 
          eval_set=[(X_val, y_val)],
          early_stopping_rounds=50,
          verbose=False)

# LightGBM  
model.fit(X_train, y_train,
          eval_set=[(X_val, y_val)],
          callbacks=[lgb.early_stopping(50)])

# CatBoost
model.fit(X_train, y_train,
          eval_set=(X_val, y_val),
          early_stopping_rounds=50)
```

### 3. **Feature Selection** ⭐⭐
**Impact**: +1-2% | **Difficulty**: Easy

**Solution**: Remove bottom 20% of features after initial training:
```python
from sklearn.feature_selection import SelectFromModel

# After training first model
selector = SelectFromModel(trained_model, threshold='20th percentile', prefit=True)
X_train_selected = selector.transform(X_train)
X_val_selected = selector.transform(X_val)
X_test_selected = selector.transform(X_test)

# Retrain models on selected features
```

### 4. **Stacking Ensemble** ⭐⭐⭐
**Impact**: +1-2% | **Difficulty**: Medium

**Solution**: Replace voting ensemble with stacking:
```python
from sklearn.ensemble import StackingClassifier
from sklearn.linear_model import LogisticRegression

stacking = StackingClassifier(
    estimators=[('xgb', xgb_model), ('lgb', lgb_model), ('cat', cat_model)],
    final_estimator=LogisticRegression(),
    cv=TimeSeriesSplit(n_splits=3),
    stack_method='predict_proba'
)
stacking.fit(X_train, y_train)
```

### 5. **ROC AUC Scoring** ⭐⭐
**Impact**: +0.5-1% | **Difficulty**: Easy

**Solution**: Use ROC AUC instead of accuracy for hyperparameter tuning:
```python
# In RandomizedSearchCV:
scoring='roc_auc'  # Instead of 'accuracy'
```

## Implementation Order

1. **Week 1**: Regularization + Early Stopping (2-3 hours)
2. **Week 2**: Feature Selection + ROC AUC Scoring (2-3 hours)
3. **Week 3**: Stacking Ensemble (3-4 hours)
4. **Week 4**: Advanced features (if data available) (5-10 hours)

## Expected Results

| Current | After Quick Wins | Target |
|---------|-----------------|--------|
| 63.8%   | 66-68%          | 70%+   |

## Code Changes Summary

### File: `model_training.py`

**Change 1**: Update param_grids with better regularization
```python
# Line ~40-50 (XGBoost)
param_grid = {
    'reg_alpha': [0.5, 1.0, 2.0],  # Changed
    'reg_lambda': [2.0, 3.0, 5.0],  # Changed
    'min_child_weight': [3, 5, 7],  # Changed
    'subsample': [0.7, 0.8, 0.9],  # Changed
    # ... rest stays same
}
```

**Change 2**: Add early stopping
```python
# Line ~82-83 (after RandomizedSearchCV)
best_model.fit(X_train, y_train,
                eval_set=[(X_val, y_val)],
                early_stopping_rounds=50,
                verbose=False)
```

**Change 3**: Change scoring metric
```python
# Line ~68
scoring='roc_auc',  # Changed from 'accuracy'
```

### File: `main_pipeline.py`

**Change**: Add stacking ensemble after training all models
```python
# After line ~51 (after train_all_models)
from sklearn.ensemble import StackingClassifier
from sklearn.linear_model import LogisticRegression

# Create stacking ensemble
base_models = [(name, model) for name, model in models.items() if name != 'random_forest']
if len(base_models) >= 2:
    stacking = StackingClassifier(
        estimators=base_models,
        final_estimator=LogisticRegression(),
        cv=TimeSeriesSplit(n_splits=3),
        stack_method='predict_proba'
    )
    stacking.fit(X_train, y_train)
    models['stacking'] = stacking
```

## Testing Checklist

- [ ] Regularization changes reduce validation accuracy closer to test accuracy
- [ ] Early stopping prevents overfitting
- [ ] Feature selection reduces feature count by ~20%
- [ ] Stacking ensemble improves test accuracy
- [ ] ROC AUC scoring finds better hyperparameters

## Monitoring

After implementing, check:
1. **Validation accuracy** should drop from 94.7% → ~70-75%
2. **Test accuracy** should increase from 63.8% → 66-68%
3. **Gap between val/test** should decrease (less overfitting)

## Next Steps After Quick Wins

1. **Bayesian Optimization** (replace RandomizedSearchCV)
2. **Interaction Features** (multiply top 5 features)
3. **Probability Calibration** (better calibrated probabilities)
4. **Recent Form Features** (if historical data available)

