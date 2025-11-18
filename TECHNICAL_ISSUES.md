# Technical Issues - Detailed Analysis

## Critical Bugs in predict.py

### Bug #1: predict_fight() - Reloads Entire Dataset

**File**: `predict.py`  
**Lines**: 47-48

**Current Code**:
```python
def predict_fight(fighter1_name: str, fighter2_name: str, 
                  fight_data: pd.DataFrame, 
                  model, preprocessor: DataPreprocessor) -> dict:
    # Prepare features using the preprocessor
    features_df, _ = preprocessor.prepare_features()  # ❌ BUG: Reloads ALL data
```

**Problem**:
- `prepare_features()` calls `load_data()` which reads the entire CSV file
- This happens for EVERY single prediction
- Extremely inefficient
- Cannot work with new fights not in the original dataset

**Expected Behavior**:
- Should prepare features only for the specific fight
- Should work with new data not in training set

**Fix**:
```python
def predict_fight(fighter1_name: str, fighter2_name: str, 
                  fight_data: pd.DataFrame, 
                  model, preprocessor: DataPreprocessor) -> dict:
    # Find the fight
    fight_row = fight_data[
        ((fight_data['f_1_name'] == fighter1_name) & 
         (fight_data['f_2_name'] == fighter2_name)) |
        ((fight_data['f_1_name'] == fighter2_name) & 
         (fight_data['f_2_name'] == fighter1_name))
    ]
    
    if len(fight_row) == 0:
        raise ValueError(f"Fight not found")
    
    # Prepare features for just this fight
    single_fight_data = fight_row.iloc[[0]].copy()
    
    # Use engineer_features directly (doesn't reload data)
    features_df = preprocessor.engineer_features(single_fight_data)
    
    # Get only feature columns (must match training)
    feature_cols = [col for col in features_df.columns 
                   if col not in ['event_date', 'f_1_name', 'f_2_name']]
    X_fight = features_df[feature_cols].copy()
    
    # Use training statistics for imputation
    # (Need to save these during training)
    X_fight = preprocessor.transform_features(X_fight)  # New method needed
    
    # Make prediction
    proba = model.predict_proba(X_fight)[0]
    # ... rest
```

---

### Bug #2: predict_from_csv() - Index Misalignment

**File**: `predict.py`  
**Lines**: 100-129

**Current Code**:
```python
def predict_from_csv(csv_path: str, output_path: str = 'predictions.csv'):
    # Load model and preprocessor
    model, preprocessor, model_name = load_model_and_preprocessor()
    
    # Load fight data
    fight_data = pd.read_csv(csv_path)  # ❌ New DataFrame with new indices
    
    # Prepare features
    features_df, _ = preprocessor.prepare_features()  # ❌ Uses preprocessor.raw_data
    
    # Get test set (2025) or all data
    features_df['event_date'] = pd.to_datetime(features_df['event_date'])
    X = features_df.drop(columns=['event_date'], errors='ignore')
    
    # Make predictions
    predictions = model.predict(X)
    
    # Create results DataFrame
    results = pd.DataFrame({
        'fighter1': fight_data['f_1_name'],  # ❌ Indices don't match!
        'fighter2': fight_data['f_2_name'],
        # ...
    })
```

**Problem**:
- `fight_data` is loaded from CSV with its own index (0, 1, 2, ...)
- `features_df` comes from `preprocessor.raw_data` with potentially different indices
- When creating results DataFrame, indices don't align
- Predictions may be assigned to wrong fights

**Example of the bug**:
```python
# fight_data index: [0, 1, 2]
# features_df index: [100, 101, 102] (from original dataset)
# predictions[0] corresponds to features_df[100], not fight_data[0]
```

**Fix**:
```python
def predict_from_csv(csv_path: str, output_path: str = 'predictions.csv'):
    # Load model and preprocessor
    model, preprocessor, model_name = load_model_and_preprocessor()
    
    # Load fight data
    fight_data = pd.read_csv(csv_path)
    
    # Reset index to ensure alignment
    fight_data = fight_data.reset_index(drop=True)
    
    # Prepare features from the NEW data
    # Need to set preprocessor.raw_data to new data temporarily
    original_data = preprocessor.raw_data
    preprocessor.raw_data = fight_data
    
    try:
        features_df, _ = preprocessor.prepare_features()
        
        # Ensure indices align
        features_df = features_df.reset_index(drop=True)
        
        # Get features (without event_date)
        X = features_df.drop(columns=['event_date'], errors='ignore')
        
        # Align feature columns with training
        X = X[preprocessor.feature_columns]  # Must save during training
        
        # Handle missing values using training statistics
        X = preprocessor.transform_features(X)
        
        # Make predictions
        predictions = model.predict(X)
        probabilities = model.predict_proba(X)
        
        # Create results - indices now align
        results = pd.DataFrame({
            'fighter1': fight_data['f_1_name'],
            'fighter2': fight_data['f_2_name'],
            'predicted_winner': [
                fight_data['f_1_name'].iloc[i] if pred == 1 
                else fight_data['f_2_name'].iloc[i] 
                for i, pred in enumerate(predictions)
            ],
            'fighter1_win_probability': probabilities[:, 1],
            'fighter2_win_probability': probabilities[:, 0],
            'confidence': np.max(probabilities, axis=1),
            'event_date': fight_data['event_date'] if 'event_date' in fight_data.columns else None
        })
    finally:
        # Restore original data
        preprocessor.raw_data = original_data
    
    results.to_csv(output_path, index=False)
    return results
```

---

### Bug #3: Missing Value Handling Uses Wrong Statistics

**File**: `predict.py`  
**Lines**: 64-65, 111-112

**Current Code**:
```python
# In predict_fight()
X_fight = X_fight.fillna(X_fight.median())  # ❌ Uses prediction-time median
X_fight = X_fight.fillna(0)

# In predict_from_csv()
X = X.fillna(X.median())  # ❌ Uses prediction-time median
X = X.fillna(0)
```

**Problem**:
- Uses median computed from prediction data, not training data
- Causes data distribution shift
- Inconsistent with training pipeline which uses training medians

**Fix**:
```python
# During training, save imputation statistics
class DataPreprocessor:
    def __init__(self, ...):
        self.imputation_stats = {}  # Store medians/means
    
    def handle_missing_values(self, X_train, X_val, X_test):
        # Compute and store statistics from training data
        numeric_cols = X_train.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            median_val = X_train[col].median()
            self.imputation_stats[col] = median_val
            # ... apply to train/val/test
        
    def transform_features(self, X_new):
        """Transform new data using training statistics"""
        X_transformed = X_new.copy()
        for col, median_val in self.imputation_stats.items():
            if col in X_transformed.columns:
                X_transformed[col] = X_transformed[col].fillna(median_val)
        X_transformed = X_transformed.fillna(0)
        return X_transformed
```

---

### Bug #4: Feature Column Mismatch

**File**: `predict.py`  
**Lines**: 61, 108

**Current Code**:
```python
# No guarantee features match training features
X_fight = features_df.iloc[[fight_idx]].drop(columns=['event_date'], errors='ignore')
X = features_df.drop(columns=['event_date'], errors='ignore')
```

**Problem**:
- No validation that features match training features
- Missing features → KeyError
- Extra features → Model may ignore or error
- Feature order matters for some models

**Fix**:
```python
class DataPreprocessor:
    def __init__(self, ...):
        self.feature_columns = None  # Store feature list
    
    def prepare_features(self):
        # ... existing code ...
        feature_cols = [col for col in numeric_cols if col not in exclude_cols]
        self.feature_columns = feature_cols  # Save feature list
        # ...
    
    def transform_features(self, X_new):
        """Ensure features match training features"""
        # Check for missing features
        missing = set(self.feature_columns) - set(X_new.columns)
        if missing:
            raise ValueError(f"Missing features: {missing}")
        
        # Select only training features in correct order
        X_aligned = X_new[self.feature_columns].copy()
        
        # Handle missing values
        X_aligned = self._impute_missing(X_aligned)
        
        return X_aligned
```

---

## Configuration Issues

### Issue #1: Config Import Inconsistency

**Files**: `main_pipeline.py`, `config.py`, `src/data/config.py`

**Problem**:
- `main_pipeline.py` line 13: `import src.data.config`
- But root `config.py` exists and may be intended for use
- Some files use `import config`, others use `import src.data.config`

**Current State**:
```python
# main_pipeline.py
import src.data.config  # Uses src/data/config.py

# config.py (root)
# Has different DATA_PATH: 'UFC_full_data_silver.csv'
# vs src/data/config.py: '../UFC_full_data_silver.csv'
```

**Fix**:
1. Choose one config location
2. Update all imports consistently
3. Use relative imports or absolute imports consistently

**Recommendation**: Use root `config.py` and update `main_pipeline.py`:
```python
# main_pipeline.py
import config  # Use root config.py
```

---

## Data Preprocessing Issues

### Issue #1: No Feature Column Storage

**File**: `data_preprocessing.py`

**Problem**:
- Feature columns are computed but not stored
- Cannot reproduce exact feature set for prediction
- Feature order not preserved

**Fix**:
```python
class DataPreprocessor:
    def prepare_features(self):
        # ... existing code ...
        feature_cols = [col for col in numeric_cols if col not in exclude_cols]
        self.feature_columns = feature_cols  # Store it!
        # ...
```

### Issue #2: No Imputation Statistics Storage

**File**: `data_preprocessing.py`

**Problem**:
- Imputation medians computed but not stored
- Cannot apply same imputation to new data

**Fix**:
```python
class DataPreprocessor:
    def handle_missing_values(self, X_train, X_val, X_test):
        self.imputation_stats = {}
        numeric_cols = X_train.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            median_val = X_train[col].median()
            self.imputation_stats[col] = median_val  # Store it!
            # ...
```

---

## Model Training Issues

### Issue #1: No Feature List Saved with Model

**File**: `model_training.py`, `main_pipeline.py`

**Problem**:
- Model saved but feature list not saved
- Cannot ensure feature alignment during prediction

**Fix**:
```python
# In main_pipeline.py, save feature list
results_summary = {
    'best_model': best_model_name,
    'feature_columns': list(X_train.columns),  # Save feature list
    'imputation_stats': preprocessor.imputation_stats,  # Save stats
    # ...
}
```

---

## Testing Gaps

### Missing Tests

1. **No test for predict_fight()**:
   - Should test with new fight data
   - Should test index alignment
   - Should test feature alignment

2. **No test for predict_from_csv()**:
   - Should test with new CSV
   - Should test index alignment
   - Should test feature matching

3. **No integration test**:
   - Train → Save → Load → Predict workflow
   - End-to-end validation

---

## Summary of Required Fixes

### Critical (Must Fix)
1. ✅ Fix `predict_fight()` to not reload all data
2. ✅ Fix `predict_from_csv()` index alignment
3. ✅ Save and use training statistics for imputation
4. ✅ Save and validate feature columns

### Important (Should Fix)
5. ✅ Standardize config imports
6. ✅ Add input validation
7. ✅ Add error handling
8. ✅ Add feature alignment checks

### Nice to Have
9. ⚠️ Add logging
10. ⚠️ Add tests
11. ⚠️ Add type hints
12. ⚠️ Add documentation

---

## Recommended Refactoring

### New Methods Needed in DataPreprocessor

```python
class DataPreprocessor:
    def transform_features(self, X_new: pd.DataFrame) -> pd.DataFrame:
        """
        Transform new data using training statistics.
        Ensures feature alignment and proper imputation.
        """
        # 1. Validate feature columns exist
        # 2. Select features in correct order
        # 3. Apply imputation using training statistics
        # 4. Return transformed features
    
    def prepare_features_for_fight(self, fight_data: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare features for a single fight or new fights.
        Does not reload entire dataset.
        """
        # 1. Engineer features for this fight
        # 2. Select feature columns
        # 3. Return features ready for prediction
```

### New Methods Needed in ModelTrainer

```python
class ModelTrainer:
    def save_model_metadata(self, model, feature_columns, output_path):
        """
        Save model along with metadata needed for prediction.
        """
        metadata = {
            'model': model,
            'feature_columns': feature_columns,
            'model_type': type(model).__name__
        }
        # Save to pickle or JSON
```

---

**Last Updated**: 2025-01-XX
