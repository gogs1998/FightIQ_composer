# Accuracy Improvement Recommendations

Based on your current pipeline achieving ~63.8% accuracy, here are actionable improvements to push toward 70%+:

## 1. **Feature Engineering Enhancements**

### A. Temporal/Recency Features (High Impact)
```python
# Add to engineer_features():
# Recent form (last 3-5 fights) - if you can calculate from historical data
features_df['f_1_recent_wins'] = # wins in last 3 fights
features_df['f_1_recent_win_pct'] = # win % in last 5 fights
features_df['f_2_recent_wins'] = # wins in last 3 fights
features_df['f_2_recent_win_pct'] = # win % in last 5 fights
features_df['recent_form_diff'] = f1_recent_win_pct - f2_recent_win_pct

# Time since last fight (rest vs ring rust)
features_df['f_1_days_since_last_fight'] = # days between fights
features_df['f_2_days_since_last_fight'] = # days between fights
features_df['rest_advantage'] = f2_days_since_last_fight - f1_days_since_last_fight
```

### B. Opponent Quality Features
```python
# Average opponent ranking/record (if calculable)
features_df['f_1_avg_opponent_rank'] = # average ranking of past opponents
features_df['f_2_avg_opponent_rank'] = # average ranking of past opponents
features_df['opponent_quality_diff'] = f2_avg_opponent_rank - f1_avg_opponent_rank

# Strength of schedule
features_df['f_1_sos'] = # strength of schedule metric
features_df['f_2_sos'] = # strength of schedule metric
```

### C. Interaction Features
```python
# Multiplicative interactions (often powerful)
features_df['win_pct_x_odds'] = features_df['f_1_win_pct'] * features_df['f_1_implied_prob']
features_df['experience_x_age'] = features_df['f_1_total_fights'] * features_df['f_1_age']
features_df['reach_x_height'] = features_df['f_1_fighter_reach_cm'] * features_df['f_1_fighter_height_cm']
```

### D. Polynomial Features (for key predictors)
```python
# Square/cube of most important features
top_features = ['win_pct_diff', 'odds_diff', 'slpm_diff']  # from feature importance
for feat in top_features:
    features_df[f'{feat}_squared'] = features_df[feat] ** 2
    features_df[f'{feat}_cubed'] = features_df[feat] ** 3
```

## 2. **Feature Selection & Dimensionality Reduction**

### A. Remove Low-Importance Features
```python
# After training initial model, remove bottom 20% of features
from sklearn.feature_selection import SelectFromModel

selector = SelectFromModel(best_model, threshold='20th percentile', prefit=True)
X_train_selected = selector.transform(X_train)
X_val_selected = selector.transform(X_val)
X_test_selected = selector.transform(X_test)
```

### B. Correlation-Based Feature Removal
```python
# Remove highly correlated features (>0.95 correlation)
corr_matrix = X_train.corr().abs()
upper_tri = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
high_corr_features = [column for column in upper_tri.columns if any(upper_tri[column] > 0.95)]
X_train = X_train.drop(columns=high_corr_features)
```

## 3. **Advanced Model Techniques**

### A. Stacking Ensemble (Meta-Learner)
```python
from sklearn.ensemble import StackingClassifier
from sklearn.linear_model import LogisticRegression

# Use predictions from base models as features for meta-learner
base_models = [
    ('xgb', best_xgb_model),
    ('lgb', best_lgb_model),
    ('cat', best_cat_model)
]

stacking_model = StackingClassifier(
    estimators=base_models,
    final_estimator=LogisticRegression(),
    cv=TimeSeriesSplit(n_splits=3),
    stack_method='predict_proba'
)
```

### B. Calibrated Models (Better Probabilities)
```python
from sklearn.calibration import CalibratedClassifierCV

calibrated_model = CalibratedClassifierCV(
    base_model,
    method='isotonic',  # or 'sigmoid'
    cv=TimeSeriesSplit(n_splits=3)
)
```

### C. Class Weight Balancing
```python
# If class imbalance exists
from sklearn.utils.class_weight import compute_class_weight

class_weights = compute_class_weight('balanced', classes=np.unique(y_train), y=y_train)
class_weight_dict = dict(zip(np.unique(y_train), class_weights))

# Use in models
xgb_model = xgb.XGBClassifier(
    scale_pos_weight=class_weights[1]/class_weights[0],
    # ... other params
)
```

## 4. **Hyperparameter Optimization Improvements**

### A. Bayesian Optimization (More Efficient)
```python
from skopt import BayesSearchCV
from skopt.space import Real, Integer

# More efficient than random search
search = BayesSearchCV(
    model,
    search_spaces={
        'n_estimators': Integer(100, 1000),
        'max_depth': Integer(3, 10),
        'learning_rate': Real(0.01, 0.3, prior='log-uniform'),
    },
    n_iter=100,  # More iterations possible
    cv=TimeSeriesSplit(n_splits=3),
    scoring='roc_auc',
    random_state=42
)
```

### B. More Aggressive Regularization (Reduce Overfitting)
```python
# Current validation accuracy (94.7%) suggests overfitting
# Increase regularization:
param_grid = {
    'reg_alpha': [0.1, 0.5, 1.0, 2.0],  # L1 regularization
    'reg_lambda': [1.5, 2.0, 3.0, 5.0],  # L2 regularization
    'min_child_weight': [3, 5, 7, 10],  # Higher = more conservative
    'max_depth': [3, 4, 5],  # Shallower trees
    'subsample': [0.7, 0.8, 0.9],  # More aggressive
    'colsample_bytree': [0.7, 0.8, 0.9],
}
```

## 5. **Data Quality Improvements**

### A. Better Missing Value Handling
```python
# Instead of median, use more sophisticated imputation
from sklearn.impute import KNNImputer

imputer = KNNImputer(n_neighbors=5)
X_train_imputed = imputer.fit_transform(X_train)
X_val_imputed = imputer.transform(X_val)
X_test_imputed = imputer.transform(X_test)
```

### B. Outlier Handling
```python
# Cap outliers at 99th percentile
for col in X_train.columns:
    upper_bound = X_train[col].quantile(0.99)
    lower_bound = X_train[col].quantile(0.01)
    X_train[col] = X_train[col].clip(lower_bound, upper_bound)
    X_val[col] = X_val[col].clip(lower_bound, upper_bound)
    X_test[col] = X_test[col].clip(lower_bound, upper_bound)
```

### C. Feature Scaling (for some models)
```python
from sklearn.preprocessing import RobustScaler

# RobustScaler handles outliers better than StandardScaler
scaler = RobustScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_val_scaled = scaler.transform(X_val)
X_test_scaled = scaler.transform(X_test)
```

## 6. **Advanced Validation Strategy**

### A. Walk-Forward Validation
```python
# More realistic validation - train on past, validate on future
def walk_forward_validation(X, y, start_year, end_year):
    for year in range(start_year, end_year):
        train_mask = X['event_date'].dt.year < year
        val_mask = X['event_date'].dt.year == year
        yield X[train_mask], y[train_mask], X[val_mask], y[val_mask]
```

### B. Stratified Temporal Split
```python
# Ensure similar class distribution across splits
from sklearn.model_selection import train_test_split

# Stratify by year and target
X_train, X_val, y_train, y_val = train_test_split(
    X_train_val, y_train_val,
    test_size=0.2,
    stratify=y_train_val,  # Maintain class balance
    shuffle=False  # Still temporal
)
```

## 7. **Model-Specific Improvements**

### A. XGBoost Early Stopping
```python
# Use validation set for early stopping
xgb_model.fit(
    X_train, y_train,
    eval_set=[(X_val, y_val)],
    early_stopping_rounds=50,
    verbose=False
)
```

### B. LightGBM Categorical Features
```python
# If you have categorical features, specify them
categorical_features = ['f_1_stance_orthodox', 'f_2_stance_orthodox', ...]
lgb_model = lgb.LGBMClassifier(
    categorical_feature=categorical_features,
    # ... other params
)
```

## 8. **Post-Processing Improvements**

### A. Probability Calibration
```python
# Calibrate probabilities for better calibration
from sklearn.calibration import calibration_curve, CalibratedClassifierCV

calibrated = CalibratedClassifierCV(model, method='isotonic', cv=3)
calibrated.fit(X_train, y_train)
```

### B. Threshold Optimization
```python
# Optimize decision threshold (not always 0.5)
from sklearn.metrics import roc_curve

fpr, tpr, thresholds = roc_curve(y_val, y_pred_proba)
optimal_idx = np.argmax(tpr - fpr)
optimal_threshold = thresholds[optimal_idx]

# Use optimal threshold for predictions
y_pred_optimized = (y_pred_proba >= optimal_threshold).astype(int)
```

## 9. **Quick Wins (Easiest to Implement)**

1. **Increase hyperparameter search iterations** (50 → 100+)
2. **Add early stopping** to all gradient boosting models
3. **Remove bottom 20% of features** after initial training
4. **Use stacking ensemble** instead of voting
5. **Add interaction features** for top 5 most important features
6. **Increase regularization** to reduce overfitting (validation 94.7% → target ~70%)

## 10. **Expected Impact**

| Improvement | Expected Gain | Difficulty |
|------------|---------------|------------|
| Feature Selection | +1-2% | Easy |
| Stacking Ensemble | +1-2% | Medium |
| Better Regularization | +1-3% | Easy |
| Recent Form Features | +2-4% | Hard (needs data) |
| Bayesian Optimization | +0.5-1% | Medium |
| Probability Calibration | +0.5-1% | Easy |
| **Combined** | **+5-10%** | - |

## Implementation Priority

1. **High Priority** (Quick wins):
   - Feature selection
   - Better regularization
   - Early stopping
   - Stacking ensemble

2. **Medium Priority** (Moderate effort):
   - Bayesian optimization
   - Interaction features
   - Probability calibration

3. **Low Priority** (Requires more data/work):
   - Recent form features
   - Opponent quality metrics
   - Advanced imputation

## Next Steps

1. Start with feature selection and regularization improvements
2. Implement stacking ensemble
3. Add interaction features for top predictors
4. If data allows, add recent form features
5. Fine-tune with Bayesian optimization

