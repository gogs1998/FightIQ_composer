"""
Configuration file for Improved UFC Fight Prediction Pipeline
"""

# Data settings
DATA_PATH = '../UFC_full_data_silver.csv'  # Path relative to improved_pipeline folder
HOLDOUT_YEAR = 2025  # Year to use as test set

# Model training settings
MODELS_TO_TRAIN = ['xgboost', 'lightgbm', 'catboost']  # Removed random_forest for faster training
# Options: 'xgboost', 'lightgbm', 'catboost'

# Hyperparameter tuning settings
N_ITER_XGBOOST = 30  # Increased for better hyperparameter search
N_ITER_LIGHTGBM = 30
N_ITER_CATBOOST = 30

# Cross-validation settings
CV_SPLITS = 3  # Number of splits for time-series cross-validation

# Validation split settings
VAL_SIZE_RATIO = 0.2  # 20% of pre-holdout data for validation

# Output settings
RESULTS_DIR = 'results_improved'
SAVE_MODEL = True
SAVE_PREPROCESSOR = True
SAVE_RESULTS = True

# Feature engineering settings
USE_AGE_FEATURES = True
USE_RANKING_FEATURES = True
USE_ODDS_FEATURES = True
USE_STANCE_FEATURES = True

# Improvement settings
USE_FEATURE_SELECTION = True  # Remove bottom 20% of features
USE_STACKING = True  # Create stacking ensemble
USE_EARLY_STOPPING = True  # Use early stopping (always enabled)
USE_OPTIMAL_THRESHOLD = False  # Use optimal threshold instead of 0.5

