"""
Configuration file for UFC Fight Prediction Pipeline
Modify these settings to customize the pipeline behavior
"""

# Data settings
DATA_PATH = 'UFC_full_data_silver.csv'
HOLDOUT_YEAR = 2025  # Year to use as test set

# Model training settings
MODELS_TO_TRAIN = ['xgboost', 'lightgbm', 'catboost', 'random_forest']
# Options: 'xgboost', 'lightgbm', 'catboost', 'random_forest'

# Hyperparameter tuning settings
N_ITER_XGBOOST = 20  # Number of iterations for XGBoost hyperparameter search (reduced for faster training)
N_ITER_LIGHTGBM = 20  # Number of iterations for LightGBM hyperparameter search
N_ITER_CATBOOST = 20  # Number of iterations for CatBoost hyperparameter search
N_ITER_RANDOM_FOREST = 15  # Number of iterations for Random Forest hyperparameter search

# Cross-validation settings
CV_SPLITS = 3  # Number of splits for time-series cross-validation

# Validation split settings
VAL_SIZE_RATIO = 0.2  # 20% of pre-holdout data for validation

# Output settings
RESULTS_DIR = 'results'
SAVE_MODEL = True
SAVE_PREPROCESSOR = True
SAVE_RESULTS = True

# Feature engineering settings
USE_AGE_FEATURES = True
USE_RANKING_FEATURES = True
USE_ODDS_FEATURES = True
USE_STANCE_FEATURES = True

