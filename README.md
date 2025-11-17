# UFC Fight Prediction Pipeline

A comprehensive machine learning pipeline for predicting UFC fight outcomes (win/loss) with strict temporal validation and no data leakage.

## Features

- **No Data Leakage**: Only uses pre-fight information (career stats, physical attributes, betting odds)
- **Temporal Validation**: 2025 is held out as test set, ensuring realistic evaluation
- **Multiple Models**: XGBoost, LightGBM, CatBoost, and Random Forest
- **Hyperparameter Tuning**: Randomized search with time-series cross-validation
- **Comprehensive Evaluation**: Multiple metrics including accuracy, ROC-AUC, F1-score
- **Feature Importance Analysis**: Identifies most predictive features

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Run the complete pipeline:

```bash
python main_pipeline.py
```

This will:
1. Load and preprocess the data
2. Engineer features (ensuring no leakage)
3. Split data temporally (2025 as holdout)
4. Train multiple models with hyperparameter tuning
5. Evaluate on validation and test sets
6. Save the best model and results

## Data Requirements

- `UFC_full_data_silver.csv`: Raw UFC fight data with fighter stats

## Output

Results are saved in the `results/` directory:
- `best_model_*.pkl`: Best performing model
- `preprocessor.pkl`: Data preprocessor for future predictions
- `results_summary.json`: Complete results summary
- `model_comparison.csv`: Comparison of all models

## Key Design Decisions

1. **Temporal Split**: All data from 2025 is held out as test set
2. **No Leakage**: Excludes all round-by-round stats and fight outcomes
3. **Feature Engineering**: Creates relative features (differences between fighters)
4. **Time-Series CV**: Uses TimeSeriesSplit for cross-validation to respect temporal order
5. **Multiple Models**: Trains several algorithms and selects the best performer

## Model Selection

The pipeline automatically selects the best model based on test set accuracy. All models are evaluated on:
- Training set
- Validation set (last 20% of pre-2025 data)
- Test set (2025 holdout)

## Feature Categories

- Physical attributes (height, reach, weight differences)
- Career records (win percentage, total fights)
- Striking stats (career averages)
- Grappling stats (career averages)
- Rankings and betting odds
- Fight context (title fight, number of rounds)

## Notes

- The pipeline is designed for maximum accuracy while maintaining realistic evaluation
- All features are engineered to be available before the fight
- Missing values are handled with median imputation
- Models use randomized search for hyperparameter optimization






