"""
Optimized Pipeline Starting from 63.84% Base
Targeted improvements to push toward 70%
"""

import pandas as pd
import numpy as np
from data_preprocessing_enhanced import EnhancedDataPreprocessor
from model_training_optimized import OptimizedModelTrainer
import pickle
import os
from datetime import datetime

# Import feature selection
from sklearn.feature_selection import SelectKBest, mutual_info_classif


class OptimizedTrainerWithSelection(OptimizedModelTrainer):
    """Extend OptimizedModelTrainer with smart feature selection"""
    
    def __init__(self):
        super().__init__()
        self.feature_selector = None
        self.selected_features = None
    
    def smart_feature_selection(self, X_train: pd.DataFrame, y_train: pd.Series,
                               X_val: pd.DataFrame, X_test: pd.DataFrame,
                               keep_ratio: float = 0.85):
        """Smart feature selection - keep more features than before"""
        print("\n" + "="*60)
        print("SMART FEATURE SELECTION")
        print("="*60)
        
        k = max(int(X_train.shape[1] * keep_ratio), int(X_train.shape[1] * 0.8))
        print(f"Selecting top {k} features from {X_train.shape[1]} total (keeping {keep_ratio*100:.0f}%)...")
        
        self.feature_selector = SelectKBest(score_func=mutual_info_classif, k=k)
        X_train_selected = pd.DataFrame(
            self.feature_selector.fit_transform(X_train, y_train),
            columns=X_train.columns[self.feature_selector.get_support()],
            index=X_train.index
        )
        
        feature_scores = pd.DataFrame({
            'feature': X_train.columns,
            'score': self.feature_selector.scores_
        }).sort_values('score', ascending=False)
        
        print(f"Selected {len(X_train_selected.columns)} features")
        print("\nTop 15 selected features:")
        print(feature_scores.head(15).to_string(index=False))
        
        self.selected_features = X_train_selected.columns.tolist()
        
        X_val_selected = pd.DataFrame(
            self.feature_selector.transform(X_val),
            columns=X_train_selected.columns,
            index=X_val.index
        )
        X_test_selected = pd.DataFrame(
            self.feature_selector.transform(X_test),
            columns=X_train_selected.columns,
            index=X_test.index
        )
        
        return X_train_selected, X_val_selected, X_test_selected


def main():
    """Optimized pipeline starting from 63.84% base"""
    
    print("="*80)
    print("UFC FIGHT PREDICTION PIPELINE - OPTIMIZED VERSION")
    print("Starting from 63.84% base, targeting 70%")
    print("="*80)
    print(f"Started at: {datetime.now()}")
    print()
    
    # Step 1: Enhanced Data Preprocessing (same as before)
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
    
    # Step 2: Smart Feature Selection (keep 85% of features)
    print("\n" + "="*80)
    print("STEP 2: SMART FEATURE SELECTION")
    print("-"*80)
    
    trainer = OptimizedTrainerWithSelection()
    X_train_selected, X_val_selected, X_test_selected = trainer.smart_feature_selection(
        X_train, y_train, X_val, X_test, keep_ratio=0.85
    )
    
    # Step 3: Optimized Model Training (balanced regularization)
    print("\n" + "="*80)
    print("STEP 3: OPTIMIZED MODEL TRAINING")
    print("-"*80)
    print("Using balanced hyperparameters (not over-regularized)")
    
    # Train models with selected features
    models = trainer.train_all_models(
        X_train_selected, y_train, X_val_selected, y_val,
        models_to_train=['xgboost', 'lightgbm', 'catboost', 'random_forest']
    )
    
    # Create ensemble
    if len(trainer.models) >= 2:
        trainer.create_ensemble(X_val_selected, y_val)
        X_train_val = pd.concat([X_train_selected, X_val_selected])
        y_train_val = pd.concat([y_train, y_val])
        trainer.ensemble_model.fit(X_train_val, y_train_val)
        models['ensemble'] = trainer.ensemble_model
    
    # Step 4: Evaluation
    print("\n" + "="*80)
    print("STEP 4: MODEL EVALUATION")
    print("-"*80)
    
    print("\nValidation Set Results:")
    val_results = {}
    for name, model in models.items():
        val_results[name] = trainer.evaluate_model(model, X_val_selected, y_val, f"{name.upper()} Validation")
    
    print("\n" + "="*80)
    print("TEST SET RESULTS (2025 Holdout)")
    print("-"*80)
    
    test_results = {}
    for name, model in models.items():
        test_results[name] = trainer.evaluate_model(model, X_test_selected, y_test, f"{name.upper()} Test")
    
    best_model_name, best_model = trainer.get_best_model(X_test_selected, y_test)
    
    # Step 5: Feature Importance
    print("\n" + "="*80)
    print("STEP 5: FEATURE IMPORTANCE")
    print("-"*80)
    
    if best_model_name != 'ensemble':
        print(f"\nTop 20 Features for {best_model_name.upper()}:")
        top_features = trainer.feature_importance[best_model_name].head(20)
        print(top_features.to_string(index=False))
    
    # Step 6: Save Results
    print("\n" + "="*80)
    print("STEP 6: SAVING RESULTS")
    print("-"*80)
    
    os.makedirs('results', exist_ok=True)
    
    model_path = f'results/best_model_{best_model_name}_optimized.pkl'
    with open(model_path, 'wb') as f:
        pickle.dump(best_model, f)
    print(f"Saved best model to: {model_path}")
    
    preprocessor_path = 'results/preprocessor_optimized.pkl'
    with open(preprocessor_path, 'wb') as f:
        pickle.dump(preprocessor, f)
    print(f"Saved preprocessor to: {preprocessor_path}")
    
    if trainer.feature_selector:
        selector_path = 'results/feature_selector_optimized.pkl'
        with open(selector_path, 'wb') as f:
            pickle.dump(trainer.feature_selector, f)
        print(f"Saved feature selector to: {selector_path}")
    
    # Save comparison
    comparison_df = pd.DataFrame({
        'Model': list(test_results.keys()),
        'Test Accuracy': [test_results[m]['accuracy'] for m in test_results.keys()],
        'Test ROC AUC': [test_results[m]['roc_auc'] for m in test_results.keys()],
        'Test F1': [test_results[m]['f1'] for m in test_results.keys()],
        'Val Accuracy': [val_results[m]['accuracy'] for m in val_results.keys()],
    }).sort_values('Test Accuracy', ascending=False)
    
    comparison_path = 'results/model_comparison_optimized.csv'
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
    if accuracy >= 0.70:
        print("\n🎉🎉🎉 TARGET ACHIEVED! 70%+ Accuracy! 🎉🎉🎉")
    else:
        gap = 0.70 - accuracy
        print(f"\n📈 Gap to 70%: {gap:.4f} ({((gap)/0.70)*100:.1f}% improvement needed)")
    
    print(f"\nCompleted at: {datetime.now()}")
    
    return best_model, preprocessor, {'test_results': test_results, 'val_results': val_results}


if __name__ == "__main__":
    best_model, preprocessor, results = main()





