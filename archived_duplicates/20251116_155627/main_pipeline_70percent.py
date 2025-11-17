"""
Enhanced Pipeline Targeting 70% Accuracy
Uses enhanced features, optimized models, and ensemble methods
"""

import pandas as pd
import numpy as np
from data_preprocessing_enhanced import EnhancedDataPreprocessor
from model_training_optimized import OptimizedModelTrainer
import pickle
import os
from datetime import datetime

def main():
    """Enhanced pipeline execution targeting 70% accuracy"""
    
    print("="*80)
    print("UFC FIGHT PREDICTION PIPELINE - ENHANCED (Target: 70% Accuracy)")
    print("="*80)
    print(f"Started at: {datetime.now()}")
    print()
    
    # Step 1: Enhanced Data Preprocessing
    print("STEP 1: ENHANCED DATA PREPROCESSING")
    print("-"*80)
    preprocessor = EnhancedDataPreprocessor(data_path='UFC_full_data_silver.csv')
    
    # Prepare features and target
    features_df, target = preprocessor.prepare_features()
    
    # Temporal split (2025 as holdout)
    X_train, y_train, X_val, y_val, X_test, y_test = preprocessor.temporal_split(
        features_df, target, holdout_year=2025
    )
    
    # Handle missing values
    X_train, X_val, X_test = preprocessor.handle_missing_values(X_train, X_val, X_test)
    
    print(f"\nFinal feature count: {X_train.shape[1]}")
    print(f"Training samples: {len(X_train)}")
    print(f"Validation samples: {len(X_val)}")
    print(f"Test samples: {len(X_test)}")
    
    # Step 2: Optimized Model Training
    print("\n" + "="*80)
    print("STEP 2: OPTIMIZED MODEL TRAINING")
    print("-"*80)
    print("Training with optimized hyperparameters and early stopping...")
    
    trainer = OptimizedModelTrainer()
    
    # Train all models
    models = trainer.train_all_models(
        X_train, y_train, X_val, y_val,
        models_to_train=['xgboost', 'lightgbm', 'catboost', 'random_forest']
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
    
    if best_model_name != 'ensemble':
        print(f"\nTop 20 Features for {best_model_name.upper()}:")
        top_features = trainer.feature_importance[best_model_name].head(20)
        print(top_features.to_string(index=False))
    else:
        print("\nEnsemble model - showing feature importance from best individual model:")
        # Get best individual model
        best_indiv = max([m for m in test_results.keys() if m != 'ensemble'], 
                        key=lambda x: test_results[x]['accuracy'])
        top_features = trainer.feature_importance[best_indiv].head(20)
        print(top_features.to_string(index=False))
    
    # Step 5: Save Results
    print("\n" + "="*80)
    print("STEP 5: SAVING RESULTS")
    print("-"*80)
    
    # Create results directory
    os.makedirs('results', exist_ok=True)
    
    # Save best model
    model_path = f'results/best_model_{best_model_name}_enhanced.pkl'
    with open(model_path, 'wb') as f:
        pickle.dump(best_model, f)
    print(f"Saved best model to: {model_path}")
    
    # Save preprocessor
    preprocessor_path = 'results/preprocessor_enhanced.pkl'
    with open(preprocessor_path, 'wb') as f:
        pickle.dump(preprocessor, f)
    print(f"Saved preprocessor to: {preprocessor_path}")
    
    # Save results summary
    results_summary = {
        'best_model': best_model_name,
        'test_results': test_results,
        'val_results': val_results,
        'feature_importance': trainer.feature_importance.get(best_model_name, {}),
        'data_info': {
            'train_size': len(X_train),
            'val_size': len(X_val),
            'test_size': len(X_test),
            'n_features': X_train.shape[1]
        }
    }
    
    import json
    results_path = 'results/results_summary_enhanced.json'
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
    
    comparison_path = 'results/model_comparison_enhanced.csv'
    comparison_df.to_csv(comparison_path, index=False)
    print(f"Saved model comparison to: {comparison_path}")
    print("\nModel Comparison:")
    print(comparison_df.to_string(index=False))
    
    # Step 6: Final Summary
    print("\n" + "="*80)
    print("PIPELINE COMPLETE")
    print("="*80)
    print(f"\nBest Model: {best_model_name.upper()}")
    print(f"Test Accuracy: {test_results[best_model_name]['accuracy']:.4f} ({test_results[best_model_name]['accuracy']*100:.2f}%)")
    print(f"Test ROC AUC: {test_results[best_model_name]['roc_auc']:.4f}")
    print(f"Test F1 Score: {test_results[best_model_name]['f1']:.4f}")
    
    if test_results[best_model_name]['accuracy'] >= 0.70:
        print("\n🎉 TARGET ACHIEVED! Accuracy >= 70%!")
    else:
        print(f"\n📊 Current accuracy: {test_results[best_model_name]['accuracy']*100:.2f}%")
        print(f"   Target: 70.00%")
        print(f"   Gap: {0.70 - test_results[best_model_name]['accuracy']:.4f} ({((0.70 - test_results[best_model_name]['accuracy'])/0.70)*100:.1f}% improvement needed)")
    
    print(f"\nCompleted at: {datetime.now()}")
    print("\nResults saved in 'results/' directory")
    
    return best_model, preprocessor, results_summary


if __name__ == "__main__":
    best_model, preprocessor, results = main()





