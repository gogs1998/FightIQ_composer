"""
Quick test version - trains only 2 models with minimal iterations
Use this to verify the pipeline works, then run main_pipeline.py for full training
"""

import src.data.config

# Override for quick test
config.MODELS_TO_TRAIN = ['xgboost', 'lightgbm']  # Just 2 models
config.N_ITER_XGBOOST = 3
config.N_ITER_LIGHTGBM = 3

print("="*80)
print("QUICK TEST MODE")
print("="*80)
print("Training only 2 models with 3 iterations each")
print("This will take ~2-5 minutes to verify everything works")
print("For full training, run: python main_pipeline.py\n")

from main_pipeline import main

if __name__ == "__main__":
    best_model, preprocessor, results = main()
    print("\n" + "="*80)
    print("QUICK TEST COMPLETE!")
    print("="*80)
    print("If this worked, you can run the full pipeline with:")
    print("  python main_pipeline.py")






