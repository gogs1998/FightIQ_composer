# Priority Improvements Status

## ✅ Completed

### 1. Better Odds Imputation ✅
- **Status**: Complete
- **File**: `odds_imputation.py`
- **Results**:
  - Fighter 1 odds model: MAE 0.410, R² 0.581
  - Fighter 2 odds model: MAE 0.622, R² 0.647
  - Successfully imputes missing odds for 2025 test set
- **Integration**: Added to `data_preprocessing.py`
- **Impact**: Can now use odds features for all fights (not just 62% with odds)

### 2. Feature Interactions ✅
- **Status**: Complete
- **Added Interactions**:
  - `win_pct_x_odds`: Win percentage × Odds difference
  - `striking_x_accuracy`: Striking rate × Accuracy
  - `experience_x_age_f1/f2`: Experience × Age
  - `reach_x_height`: Reach × Height differences
  - `skill_x_physical`: Skill score × Physical advantage
- **Integration**: Added to `engineer_features()` in `data_preprocessing.py`
- **Impact**: Captures non-linear relationships between features

## 🔄 In Progress

### 3. Bayesian Optimization
- **Status**: Pending
- **Plan**: Replace `RandomizedSearchCV` with `BayesSearchCV` from `scikit-optimize`
- **Expected Impact**: +0.5-1% accuracy, more efficient hyperparameter search
- **Next Steps**: Install `scikit-optimize`, update `model_training.py`

## 📋 Summary

**Completed**: 2/3 Priority 1 improvements
**Remaining**: Bayesian optimization

## Next Steps

1. Implement Bayesian optimization
2. Retrain models with all improvements
3. Compare results with baseline
4. Update ROI analysis with improved model

## Expected Combined Impact

With all Priority 1 improvements:
- **Current**: 63.09% accuracy
- **Expected**: 65-67% accuracy (+2-4%)
- **ROI**: Could improve from 159% to 170-180%+

