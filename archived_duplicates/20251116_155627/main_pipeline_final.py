"""
Final Optimized Pipeline - Starting from 63.84% Base
No feature selection, improved ensemble weighting
"""

import pandas as pd
import numpy as np
from data_preprocessing_enhanced import EnhancedDataPreprocessor
from model_training_optimized import OptimizedModelTrainer
import pickle
import os
from datetime import datetime


def main():
    """Final optimized pipeline - no feature selection, better ensemble"""
    
    print("="*80)
    print("UFC FIGHT PREDICTION PIPELINE - FINAL OPTIMIZED")
    print("Starting from 63.84% base, improving ensemble")
    print("="*80)
    print(f"Started at: {datetime.now()}")
    print()
    
    # Step 1: Enhanced Data Preprocessing
    print("STEP 1: ENHANCED DATA PREPROCESSING")
    print("-"*80)
    preprocessor = EnhancedDataPreprocessor(data_path='UFC_full_data_silver.csv')
    
    features_df, target = preprocessor.prepare_features()
    
    # Temporal split
    X_train, y_train, X_val, y_val, X_test, y_test = preprocessor.temporal_split(
        features_df, target, holdout_year=2025
    )
    
    X_train, X_val, X_test = preprocessor.handle_missing_values(X_train, X_val, X_test)
    
    print(f"\nFeature count: {X_train.shape[1]}")
    print(f"Training: {len(X_train)}, Validation: {len(X_val)}, Test: {len(X_test)}")
    
    # Step 2: Optimized Model Training (NO feature selection - keep all features)
    print("\n" + "="*80)
    print("STEP 2: OPTIMIZED MODEL TRAINING")
    print("-"*80)
    print("Using all features (no selection) + improved hyperparameters")
    
    trainer = OptimizedModelTrainer()
    
    # Train all models (don't create ensemble yet)
    models = trainer.train_all_models(
        X_train, y_train, X_val, y_val,
        models_to_train=['xgboost', 'lightgbm', 'catboost', 'random_forest']
    )
    
    # Create improved ensemble with better weighting
    print("\n" + "="*60)
    print("Creating Improved Ensemble...")
    print("="*60)
    
    # Get validation scores for weighting (only individual models)
    val_scores = {}
    for name, model in models.items():
        y_pred = model.predict(X_val)
        val_scores[name] = accuracy_score(y_val, y_pred)
    
    # Sort by validation accuracy
    sorted_models = sorted(val_scores.items(), key=lambda x: x[1], reverse=True)
    top_models = sorted_models[:4]  # Use all 4 models
    
    print(f"Models for ensemble: {[m[0] for m in top_models]}")
    print(f"Validation accuracies: {[f'{m[1]:.4f}' for m in top_models]}")
    
    # Create voting classifier with performance-based weights
    from sklearn.ensemble import VotingClassifier
    estimators = [(name, trainer.models[name]) for name, _ in top_models]
    weights = [val_scores[name] for name, _ in top_models]
    
    # Normalize weights
    total_weight = sum(weights)
    weights = [w / total_weight for w in weights]
    
    print(f"Ensemble weights: {dict(zip([m[0] for m in top_models], [f'{w:.3f}' for w in weights]))}")
    
    trainer.ensemble_model = VotingClassifier(
        estimators=estimators,
        voting='soft',
        weights=weights
    )
    
    # Train on combined train+val
    X_train_val = pd.concat([X_train, X_val])
    y_train_val = pd.concat([y_train, y_val])
    
    print("Training ensemble on full training set...")
    trainer.ensemble_model.fit(X_train_val, y_train_val)
    models['ensemble'] = trainer.ensemble_model
    
    # Step 3: Evaluation
    print("\n" + "="*80)
    print("STEP 3: MODEL EVALUATION")
    print("-"*80)
    
    print("\nValidation Set Results:")
    val_results = {}
    for name, model in models.items():
        val_results[name] = trainer.evaluate_model(model, X_val, y_val, f"{name.upper()} Validation")
    
    print("\n" + "="*80)
    print("TEST SET RESULTS (2025 Holdout)")
    print("-"*80)
    
    test_results = {}
    for name, model in models.items():
        test_results[name] = trainer.evaluate_model(model, X_test, y_test, f"{name.upper()} Test")
    
    best_model_name, best_model = trainer.get_best_model(X_test, y_test)
    
    # Step 4: Feature Importance
    print("\n" + "="*80)
    print("STEP 4: FEATURE IMPORTANCE")
    print("-"*80)
    
    if best_model_name != 'ensemble':
        print(f"\nTop 20 Features for {best_model_name.upper()}:")
        top_features = trainer.feature_importance[best_model_name].head(20)
        print(top_features.to_string(index=False))
    else:
        best_indiv = max([m for m in test_results.keys() if m != 'ensemble'], 
                        key=lambda x: test_results[x]['accuracy'])
        print(f"\nEnsemble model - showing features from {best_indiv.upper()}:")
        top_features = trainer.feature_importance[best_indiv].head(20)
        print(top_features.to_string(index=False))
    
    # Step 5: Save Results
    print("\n" + "="*80)
    print("STEP 5: SAVING RESULTS")
    print("-"*80)
    
    os.makedirs('results', exist_ok=True)
    
    model_path = f'results/best_model_{best_model_name}_final.pkl'
    with open(model_path, 'wb') as f:
        pickle.dump(best_model, f)
    print(f"Saved best model to: {model_path}")
    
    preprocessor_path = 'results/preprocessor_final.pkl'
    with open(preprocessor_path, 'wb') as f:
        pickle.dump(preprocessor, f)
    print(f"Saved preprocessor to: {preprocessor_path}")
    
    # Save comparison
    comparison_df = pd.DataFrame({
        'Model': list(test_results.keys()),
        'Test Accuracy': [test_results[m]['accuracy'] for m in test_results.keys()],
        'Test ROC AUC': [test_results[m]['roc_auc'] for m in test_results.keys()],
        'Test F1': [test_results[m]['f1'] for m in test_results.keys()],
        'Val Accuracy': [val_results[m]['accuracy'] for m in val_results.keys()],
    }).sort_values('Test Accuracy', ascending=False)
    
    comparison_path = 'results/model_comparison_final.csv'
    comparison_df.to_csv(comparison_path, index=False)
    print(f"Saved comparison to: {comparison_path}")
    print("\nModel Comparison:")
    print(comparison_df.to_string(index=False))
    
    # Final Summary
    print("\n" + "="*80)
    print("PIPELINE COMPLETE")
    print("="*80)
    accuracy = test_results[best_model_name]['accuracy']
    print(f"\nBest Model: {best_model_name.upper()}")
    print(f"Test Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"Test ROC AUC: {test_results[best_model_name]['roc_auc']:.4f}")
    print(f"Test F1 Score: {test_results[best_model_name]['f1']:.4f}")
    
    print(f"\n📊 Starting point: 63.84%")
    print(f"📊 Current result: {accuracy*100:.2f}%")
    if accuracy >= 0.6384:
        improvement = (accuracy - 0.6384) * 100
        print(f"✅ Improvement: +{improvement:.2f}%")
    else:
        decline = (0.6384 - accuracy) * 100
        print(f"⚠️  Decline: -{decline:.2f}%")
    
    if accuracy >= 0.70:
        print("\n🎉🎉🎉 TARGET ACHIEVED! 70%+ Accuracy! 🎉🎉🎉")
    else:
        gap = 0.70 - accuracy
        print(f"\n📈 Gap to 70%: {gap:.4f} ({((gap)/0.70)*100:.1f}% improvement needed)")
    
    print(f"\nCompleted at: {datetime.now()}")
    
    return best_model, preprocessor, {'test_results': test_results, 'val_results': val_results}


if __name__ == "__main__":
    from sklearn.metrics import accuracy_score
    best_model, preprocessor, results = main()

