"""
Main Pipeline Script for UFC Fight Prediction
Orchestrates data preprocessing, feature engineering, model training, and evaluation
"""

import pandas as pd
import numpy as np
from src.data.data_preprocessing import DataPreprocessor
from src.models.model_training import ModelTrainer
import pickle
import os
from datetime import datetime
import src.data.config

def main():
    """Main pipeline execution"""
    
    print("="*80)
    print("UFC FIGHT PREDICTION PIPELINE")
    print("="*80)
    print(f"Started at: {datetime.now()}")
    print()
    
    # Step 1: Data Preprocessing
    print("STEP 1: DATA PREPROCESSING")
    print("-"*80)
    preprocessor = DataPreprocessor(data_path=config.DATA_PATH)
    
    # Prepare features and target
    features_df, target = preprocessor.prepare_features()
    
    # Temporal split (2025 as holdout)
    X_train, y_train, X_val, y_val, X_test, y_test = preprocessor.temporal_split(
        features_df, target, holdout_year=config.HOLDOUT_YEAR
    )
    
    # Handle missing values
    X_train, X_val, X_test = preprocessor.handle_missing_values(X_train, X_val, X_test)
    
    # Step 2: Model Training
    print("\n" + "="*80)
    print("STEP 2: MODEL TRAINING")
    print("-"*80)
    
    trainer = ModelTrainer()
    
    # Train all models
    models = trainer.train_all_models(
        X_train, y_train, X_val, y_val,
        models_to_train=config.MODELS_TO_TRAIN
    )
    
    # Step 3: Evaluation
    print("\n" + "="*80)
    print("STEP 3: MODEL EVALUATION")
    print("-"*80)
    
    # Evaluate on validation set
    print("\nValidation Set Results:")
    val_results = {}
    for name, model in models.items():
        val_results[name] = trainer.evaluate_model(model, X_val, y_val, f"{name.upper()} Validation")
    
    # Evaluate on test set (holdout 2025)
    print("\n" + "="*80)
    print("TEST SET RESULTS (2025 Holdout)")
    print("-"*80)
    
    test_results = {}
    for name, model in models.items():
        test_results[name] = trainer.evaluate_model(model, X_test, y_test, f"{name.upper()} Test")
    
    # Find best model
    best_model_name, best_model = trainer.get_best_model(X_test, y_test)
    
    # Step 4: Feature Importance Analysis
    print("\n" + "="*80)
    print("STEP 4: FEATURE IMPORTANCE ANALYSIS")
    print("-"*80)
    
    print(f"\nTop 20 Features for {best_model_name.upper()}:")
    top_features = trainer.feature_importance[best_model_name].head(20)
    print(top_features.to_string(index=False))
    
    # Step 5: Save Results
    print("\n" + "="*80)
    print("STEP 5: SAVING RESULTS")
    print("-"*80)
    
    # Create results directory
    os.makedirs(config.RESULTS_DIR, exist_ok=True)
    
    # Save best model
    if config.SAVE_MODEL:
        model_path = f'{config.RESULTS_DIR}/best_model_{best_model_name}.pkl'
        with open(model_path, 'wb') as f:
            pickle.dump(best_model, f)
        print(f"Saved best model to: {model_path}")
    
    # Save preprocessor
    if config.SAVE_PREPROCESSOR:
        preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
        with open(preprocessor_path, 'wb') as f:
            pickle.dump(preprocessor, f)
        print(f"Saved preprocessor to: {preprocessor_path}")
    
    # Save results summary
    results_summary = {
        'best_model': best_model_name,
        'test_results': test_results,
        'val_results': val_results,
        'best_params': trainer.best_params[best_model_name],
        'feature_importance': trainer.feature_importance[best_model_name].to_dict('records'),
        'data_info': {
            'train_size': len(X_train),
            'val_size': len(X_val),
            'test_size': len(X_test),
            'n_features': X_train.shape[1]
        }
    }
    
    import json
    if config.SAVE_RESULTS:
        results_path = f'{config.RESULTS_DIR}/results_summary.json'
        # Convert numpy types to Python types for JSON serialization
        def convert_to_serializable(obj):
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {k: convert_to_serializable(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_to_serializable(item) for item in obj]
            return obj
        
        with open(results_path, 'w') as f:
            json.dump(convert_to_serializable(results_summary), f, indent=2)
        print(f"Saved results summary to: {results_path}")
        
        # Save detailed comparison
        comparison_df = pd.DataFrame({
            'Model': list(test_results.keys()),
            'Test Accuracy': [test_results[m]['accuracy'] for m in test_results.keys()],
            'Test ROC AUC': [test_results[m]['roc_auc'] for m in test_results.keys()],
            'Test F1': [test_results[m]['f1'] for m in test_results.keys()],
            'Val Accuracy': [val_results[m]['accuracy'] for m in val_results.keys()],
            'Val ROC AUC': [val_results[m]['roc_auc'] for m in val_results.keys()],
        }).sort_values('Test Accuracy', ascending=False)
        
        comparison_path = f'{config.RESULTS_DIR}/model_comparison.csv'
        comparison_df.to_csv(comparison_path, index=False)
        print(f"Saved model comparison to: {comparison_path}")
        print("\nModel Comparison:")
        print(comparison_df.to_string(index=False))
    
    # Step 6: Final Summary
    print("\n" + "="*80)
    print("PIPELINE COMPLETE")
    print("="*80)
    print(f"\nBest Model: {best_model_name.upper()}")
    print(f"Test Accuracy: {test_results[best_model_name]['accuracy']:.4f}")
    print(f"Test ROC AUC: {test_results[best_model_name]['roc_auc']:.4f}")
    print(f"Test F1 Score: {test_results[best_model_name]['f1']:.4f}")
    print(f"\nCompleted at: {datetime.now()}")
    print(f"\nResults saved in '{config.RESULTS_DIR}/' directory")
    
    return best_model, preprocessor, results_summary


if __name__ == "__main__":
    best_model, preprocessor, results = main()

