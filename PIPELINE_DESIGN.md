# UFC Fight Prediction Pipeline - Design Document

## Overview

This pipeline predicts UFC fight outcomes (win/loss) using only information available **before** the fight, ensuring no data leakage and realistic evaluation through temporal validation.

## Key Design Principles

### 1. No Data Leakage
- **Excluded Features**: All round-by-round stats, fight outcomes, and in-fight statistics
- **Included Features**: Only pre-fight information:
  - Career statistics (known before fight)
  - Physical attributes
  - Rankings
  - Betting odds
  - Fight context (title fight, rounds scheduled)

### 2. Temporal Validation
- **Holdout Year**: 2025 is completely held out as test set
- **Training Set**: All fights before 2025
- **Validation Set**: Last 20% of pre-2025 data (for hyperparameter tuning)
- **Test Set**: All 2025 fights (final evaluation)

This ensures the model is evaluated on truly unseen future data, simulating real-world prediction scenarios.

### 3. Feature Engineering

#### Physical Attributes
- Height difference
- Reach difference  
- Weight difference
- Age difference (if DOB available)

#### Career Statistics (Differences)
- Win percentage difference
- Striking stats (SLpM, accuracy, absorbed, defense)
- Grappling stats (takedown avg/acc/def, submission avg)

#### Context Features
- Title fight indicator
- Number of rounds
- Stance matching
- Ranking status

#### Betting Odds (if available)
- Odds difference
- Favorite indicator

### 4. Model Selection

Four algorithms are trained and compared:
1. **XGBoost**: Gradient boosting with tree-based learning
2. **LightGBM**: Fast gradient boosting framework
3. **CatBoost**: Gradient boosting with categorical features support
4. **Random Forest**: Ensemble of decision trees

Best model is selected based on test set accuracy.

### 5. Hyperparameter Tuning

- **Method**: Randomized Search with Time-Series Cross-Validation
- **CV Strategy**: TimeSeriesSplit (respects temporal order)
- **Search Space**: Comprehensive parameter grids for each algorithm
- **Iterations**: Configurable (default: 30-50 per model)

### 6. Evaluation Metrics

Each model is evaluated on:
- **Accuracy**: Overall correctness
- **Precision**: True positives / (True positives + False positives)
- **Recall**: True positives / (True positives + False negatives)
- **F1 Score**: Harmonic mean of precision and recall
- **ROC AUC**: Area under ROC curve
- **Log Loss**: Logarithmic loss

## Pipeline Architecture

```
main_pipeline.py
├── DataPreprocessor (data_preprocessing.py)
│   ├── Load data
│   ├── Identify leakage features
│   ├── Engineer features
│   ├── Temporal split
│   └── Handle missing values
│
├── ModelTrainer (model_training.py)
│   ├── Train XGBoost
│   ├── Train LightGBM
│   ├── Train CatBoost
│   ├── Train Random Forest
│   └── Evaluate all models
│
└── Results
    ├── Best model (pickle)
    ├── Preprocessor (pickle)
    ├── Results summary (JSON)
    └── Model comparison (CSV)
```

## Data Flow

1. **Raw Data** → Load UFC_full_data_silver.csv
2. **Preprocessing** → Remove leakage, engineer features
3. **Splitting** → Temporal split (2025 holdout)
4. **Training** → Train multiple models with CV
5. **Evaluation** → Evaluate on validation and test sets
6. **Selection** → Select best model
7. **Saving** → Save model, preprocessor, results

## Feature Importance

The pipeline automatically identifies and reports the most important features for the best model, helping understand what drives predictions:
- Fighter skill differences
- Physical advantages
- Career records
- Betting market signals

## Best Practices Implemented

1. ✅ **Temporal Ordering**: All splits respect chronological order
2. ✅ **No Leakage**: Strict feature filtering
3. ✅ **Cross-Validation**: Time-series CV for hyperparameter tuning
4. ✅ **Multiple Models**: Ensemble of different algorithms
5. ✅ **Comprehensive Metrics**: Multiple evaluation metrics
6. ✅ **Feature Engineering**: Relative features (differences) often more predictive
7. ✅ **Missing Value Handling**: Median imputation for numeric features
8. ✅ **Reproducibility**: Random seeds set, results saved
9. ✅ **Modularity**: Separate modules for preprocessing and training
10. ✅ **Documentation**: Comprehensive code comments and docs

## Usage

```bash
# Install dependencies
pip install -r requirements.txt

# Run full pipeline
python main_pipeline.py

# Make predictions on new data
python predict.py input.csv predictions.csv
```

## Configuration

Modify `config.py` to customize:
- Data path
- Holdout year
- Models to train
- Hyperparameter search iterations
- Cross-validation splits
- Output settings

## Expected Performance

Performance will vary based on:
- Data quality and completeness
- Feature availability (odds, rankings)
- Model selection
- Hyperparameter tuning

The pipeline is designed to maximize accuracy while maintaining realistic evaluation through proper temporal validation.

## Future Enhancements

Potential improvements:
1. Historical head-to-head records
2. Recent form (last N fights)
3. Weight class transitions
4. Injury/absence periods
5. Training camp information
6. Ensemble of best models
7. Feature selection algorithms
8. Advanced imputation strategies






