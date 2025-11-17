"""
Quick test script with reduced iterations to verify pipeline works
"""

import src.data.config

# Override config for quick testing
config.N_ITER_XGBOOST = 5
config.N_ITER_LIGHTGBM = 5
config.N_ITER_CATBOOST = 5
config.N_ITER_RANDOM_FOREST = 5
config.MODELS_TO_TRAIN = ['xgboost', 'lightgbm']  # Test with just 2 models

from main_pipeline import main

if __name__ == "__main__":
    print("Running quick test with reduced iterations...")
    print("This will verify the pipeline works correctly.")
    print("For full training, run: python main_pipeline.py\n")
    best_model, preprocessor, results = main()






