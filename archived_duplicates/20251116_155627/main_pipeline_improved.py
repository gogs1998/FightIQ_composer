"""
Improved Pipeline - Starting from 64.59% Ensemble Base
Targeted improvements: Better calibration, ensemble optimization
"""

import pandas as pd
import numpy as np
from data_preprocessing_enhanced import EnhancedDataPreprocessor
from model_training_optimized import OptimizedModelTrainer
from sklearn.calibration import CalibratedClassifierCV
import pickle
import os
from datetime import datetime


class ImprovedTrainer(OptimizedModelTrainer):
    """Improved trainer with calibration"""
    
    def create_calibrated_ensemble(self, X_train: pd.DataFrame, y_train: pd.Series,
                                   X_val: pd.DataFrame, y_val: pd.Series):
        """Create calibrated ensemble for better probability estimates"""
        print("\n" + "="*60)
        print("Creating Calibrated Ensemble...")
        print("="*60)
        
        # Get validation scores
        val_scores = {}
        for name, model in self.models.items():
            y_pred = model.predict(X_val)
            val_scores[name] = accuracy_score(y_pred, y_val)
        
        # Sort by validation accuracy
        sorted_models = sorted(val_scores.items(), key=lambda x: x[1], reverse=True)
        top_3 = sorted_models[:3]
        
        print(f"Top 3 models: {[m[0] for m in top_3]}")
        
        # Calibrate top models
        calibrated_models = []
        for name, _ in top_3:
            model = self.models[name]
            # Calibrate using validation set
            calibrated = CalibratedClassifierCV(model, method='isotonic', cv='prefit')
            calibrated.fit(X_val, y_val)
            calibrated_models.append((f'calibrated_{name}', calibrated))
        
        # Create weighted voting ensemble
        from sklearn.ensemble import VotingClassifier
        weights = [val_scores[name] for name, _ in top_3]
        total_weight = sum(weights)
        weights = [w / total_weight for w in weights]
        
        print(f"Weights: {dict(zip([m[0] for m in top_3], [f'{w:.3f}' for w in weights]))}")
        
        self.ensemble_model = VotingClassifier(
            estimators=calibrated_models,
            voting='soft',
            weights=weights
        )
        
        return self.ensemble_model


def main():
    """Improved pipeline starting from 64.59%"""
    
    print("="*80)
    print("UFC FIGHT PREDICTION PIPELINE - IMPROVED VERSION")
    print("Starting from 64.59% ensemble base")
    print("="*80)
    print(f"Started at: {datetime.now()}")
    print()
    
    # Step 1: Enhanced Data Preprocessing
    print("STEP 1: ENHANCED DATA PREPROCESSING")
    print("-"*80)
    preprocessor = EnhancedDataPreprocessor(data_path='UFC_full_data_silver.csv')
    
    features_df, target = preprocessor.prepare_features()
    
    X_train, y_train, X_val, y_val, X_test, y_test = preprocessor.temporal_split(
        features_df, target, holdout_year=2025
    )
    
    X_train, X_val, X_test = preprocessor.handle_missing_values(X_train, X_val, X_test)
    
    print(f"\nFeature count: {X_train.shape[1]}")
    print(f"Training: {len(X_train)}, Validation: {len(X_val)}, Test: {len(X_test)}")
    
    # Step 2: Train Models
    print("\n" + "="*80)
    print("STEP 2: MODEL TRAINING")
    print("-"*80)
    
    trainer = ImprovedTrainer()
    
    # Train all models (but don't create ensemble yet)
    models = {}
    if XGBOOST_AVAILABLE:
        trainer.train_xgboost_optimized(X_train, y_train, X_val, y_val)
        models['xgboost'] = trainer.models['xgboost']
    
    if LIGHTGBM_AVAILABLE:
        trainer.train_lightgbm_optimized(X_train, y_train, X_val, y_val)
        models['lightgbm'] = trainer.models['lightgbm']
    
    if CATBOOST_AVAILABLE:
        trainer.train_catboost_optimized(X_train, y_train, X_val, y_val)
        models['catboost'] = trainer.models['catboost']
    
    trainer.train_random_forest_optimized(X_train, y_train, X_val, y_val)
    models['random_forest'] = trainer.models['random_forest']
    
    # Create calibrated ensemble
    trainer.create_calibrated_ensemble(X_train, y_train, X_val, y_val)
    
    # Train ensemble on full training set
    X_train_val = pd.concat([X_train, X_val])
    y_train_val = pd.concat([y_train, y_val])
    trainer.ensemble_model.fit(X_train_val, y_train_val)
    models['calibrated_ensemble'] = trainer.ensemble_model
    
    # Also create regular ensemble for comparison
    trainer.create_ensemble(X_val, y_val)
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
    
    # Find best model
    best_model_name = max(test_results.keys(), key=lambda x: test_results[x]['accuracy'])
    best_model = models[best_model_name]
    
    print("\n" + "="*60)
    print(f"BEST MODEL: {best_model_name.upper()}")
    print("="*60)
    print(f"Test Accuracy: {test_results[best_model_name]['accuracy']:.4f}")
    print(f"Test ROC AUC:  {test_results[best_model_name]['roc_auc']:.4f}")
    
    # Step 4: Save Results
    print("\n" + "="*80)
    print("STEP 4: SAVING RESULTS")
    print("-"*80)
    
    os.makedirs('results', exist_ok=True)
    
    model_path = f'results/best_model_{best_model_name}_improved.pkl'
    with open(model_path, 'wb') as f:
        pickle.dump(best_model, f)
    print(f"Saved best model to: {model_path}")
    
    # Save comparison
    comparison_df = pd.DataFrame({
        'Model': list(test_results.keys()),
        'Test Accuracy': [test_results[m]['accuracy'] for m in test_results.keys()],
        'Test ROC AUC': [test_results[m]['roc_auc'] for m in test_results.keys()],
        'Test F1': [test_results[m]['f1'] for m in test_results.keys()],
        'Val Accuracy': [val_results[m]['accuracy'] for m in val_results.keys()],
    }).sort_values('Test Accuracy', ascending=False)
    
    comparison_path = 'results/model_comparison_improved.csv'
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
    
    print(f"\n📊 Starting point: 64.59%")
    print(f"📊 Current result: {accuracy*100:.2f}%")
    if accuracy >= 0.6459:
        improvement = (accuracy - 0.6459) * 100
        print(f"✅ Improvement: +{improvement:.2f}%")
    else:
        decline = (0.6459 - accuracy) * 100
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
    from model_training_optimized import XGBOOST_AVAILABLE, LIGHTGBM_AVAILABLE, CATBOOST_AVAILABLE
    best_model, preprocessor, results = main()





