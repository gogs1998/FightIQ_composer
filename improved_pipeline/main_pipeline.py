"""
Improved Main Pipeline Script for UFC Fight Prediction
Implements: Better regularization, early stopping, feature selection, stacking ensemble
"""

import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Add src directory to path
src_path = Path(__file__).parent.parent / 'src'
sys.path.insert(0, str(src_path))

from data.data_preprocessing import DataPreprocessor
from models.model_training import ModelTrainer
from data import config
import pickle
import os
from datetime import datetime
import json
from utils.logger import get_logger

logger = get_logger(__name__)


def main():
    """Main pipeline execution"""
    
    logger.info("="*80)
    logger.info("IMPROVED UFC FIGHT PREDICTION PIPELINE")
    logger.info("="*80)
    logger.info(f"Started at: {datetime.now()}")
    logger.info("")
    
    # Step 1: Data Preprocessing
    logger.info("STEP 1: DATA PREPROCESSING")
    logger.info("-"*80)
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
    logger.info("\n" + "="*80)
    logger.info("STEP 2: MODEL TRAINING (WITH IMPROVEMENTS)")
    logger.info("-"*80)
    
    trainer = ModelTrainer()
    
    # Train all models with improvements
    models, X_train_selected, X_val_selected, X_test_selected = trainer.train_all_models(
        X_train, y_train, X_val, y_val, X_test,
        models_to_train=config.MODELS_TO_TRAIN,
        use_feature_selection=config.USE_FEATURE_SELECTION,
        use_stacking=config.USE_STACKING
    )
    
    # Use selected features for evaluation
    if config.USE_FEATURE_SELECTION:
        X_val = X_val_selected
        X_test = X_test_selected
    
    # Step 3: Evaluation
    logger.info("\n" + "="*80)
    logger.info("STEP 3: MODEL EVALUATION")
    logger.info("-"*80)
    
    # Evaluate on validation set
    logger.info("\nValidation Set Results:")
    val_results = {}
    for name, model in models.items():
        val_results[name] = trainer.evaluate_model(
            model, X_val, y_val, 
            f"{name.upper()} Validation",
            use_optimal_threshold=config.USE_OPTIMAL_THRESHOLD
        )
    
    # Evaluate on test set (holdout 2025)
    logger.info("\n" + "="*80)
    logger.info("TEST SET RESULTS (2025 Holdout)")
    logger.info("-"*80)
    
    test_results = {}
    for name, model in models.items():
        test_results[name] = trainer.evaluate_model(
            model, X_test, y_test, 
            f"{name.upper()} Test",
            use_optimal_threshold=config.USE_OPTIMAL_THRESHOLD
        )
    
    # Find best model
    best_model_name, best_model = trainer.get_best_model(X_test, y_test)
    
    # Step 4: Feature Importance Analysis
    logger.info("\n" + "="*80)
    logger.info("STEP 4: FEATURE IMPORTANCE ANALYSIS")
    logger.info("-"*80)
    
    if best_model_name in trainer.feature_importance:
        logger.info("\nTop 20 Features for {best_model_name.upper()}:")
        top_features = trainer.feature_importance[best_model_name].head(20)
        logger.info(top_features.to_string(index=False))
    
    # Step 5: Save Results
    logger.info("\n" + "="*80)
    logger.info("STEP 5: SAVING RESULTS")
    logger.info("-"*80)
    
    # Create results directory
    os.makedirs(config.RESULTS_DIR, exist_ok=True)
    
    # Save best model
    if config.SAVE_MODEL:
        model_path = f'{config.RESULTS_DIR}/best_model_{best_model_name}.pkl'
        with open(model_path, 'wb') as f:
            pickle.dump(best_model, f)
        logger.info("Saved best model to: {model_path}")
    
    # Save preprocessor
    if config.SAVE_PREPROCESSOR:
        preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
        with open(preprocessor_path, 'wb') as f:
            pickle.dump(preprocessor, f)
        logger.info("Saved preprocessor to: {preprocessor_path}")
    
    # Save feature selector if used
    if trainer.feature_selector is not None and config.SAVE_PREPROCESSOR:
        selector_path = f'{config.RESULTS_DIR}/feature_selector.pkl'
        with open(selector_path, 'wb') as f:
            pickle.dump(trainer.feature_selector, f)
        logger.info("Saved feature selector to: {selector_path}")
    
    # Save results summary
    results_summary = {
        'best_model': best_model_name,
        'test_results': test_results,
        'val_results': val_results,
        'optimal_threshold': float(trainer.optimal_threshold),
        'data_info': {
            'train_size': len(X_train),
            'val_size': len(X_val),
            'test_size': len(X_test),
            'n_features': X_train.shape[1],
            'feature_selection_used': config.USE_FEATURE_SELECTION,
            'stacking_used': config.USE_STACKING
        }
    }
    
    # Add feature importance if available
    if best_model_name in trainer.feature_importance:
        results_summary['feature_importance'] = trainer.feature_importance[best_model_name].to_dict('records')
    
    # Add best params
    if best_model_name in trainer.best_params:
        results_summary['best_params'] = trainer.best_params[best_model_name]
    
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
        logger.info("Saved results summary to: {results_path}")
        
        # Save detailed comparison
        comparison_df = pd.DataFrame({
            'Model': list(test_results.keys()),
            'Test Accuracy': [test_results[m]['accuracy'] for m in test_results.keys()],
            'Test ROC AUC': [test_results[m]['roc_auc'] for m in test_results.keys()],
            'Test F1': [test_results[m]['f1'] for m in test_results.keys()],
            'Val Accuracy': [val_results[m]['accuracy'] for m in val_results.keys()],
            'Val ROC AUC': [val_results[m]['roc_auc'] for m in val_results.keys()],
        }).sort_values('Test ROC AUC', ascending=False)
        
        comparison_path = f'{config.RESULTS_DIR}/model_comparison.csv'
        comparison_df.to_csv(comparison_path, index=False)
        logger.info("Saved model comparison to: {comparison_path}")
        logger.info("\nModel Comparison:")
        logger.info(comparison_df.to_string(index=False))
    
    # Step 6: Final Summary
    logger.info("\n" + "="*80)
    logger.info("PIPELINE COMPLETE")
    logger.info("="*80)
    logger.info("\nBest Model: {best_model_name.upper()}")
    logger.info("Test Accuracy: {test_results[best_model_name]['accuracy']:.4f}")
    logger.info("Test ROC AUC: {test_results[best_model_name]['roc_auc']:.4f}")
    logger.info("Test F1 Score: {test_results[best_model_name]['f1']:.4f}")
    logger.info("\nValidation Accuracy: {val_results[best_model_name]['accuracy']:.4f}")
    logger.info("Validation ROC AUC: {val_results[best_model_name]['roc_auc']:.4f}")
    logger.info("\nImprovements Applied:")
    logger.info("  - Better Regularization: ✓")
    logger.info("  - Early Stopping: ✓")
    logger.info("  - ROC AUC Scoring: ✓")
    logger.info("  - Feature Selection: {'✓' if config.USE_FEATURE_SELECTION else '✗'}")
    logger.info("  - Stacking Ensemble: {'✓' if config.USE_STACKING else '✗'}")
    logger.info("\nCompleted at: {datetime.now()}")
    logger.info("\nResults saved in '{config.RESULTS_DIR}/' directory")
    
    return best_model, preprocessor, results_summary


if __name__ == "__main__":
    best_model, preprocessor, results = main()

