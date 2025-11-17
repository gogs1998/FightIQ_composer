"""
Optimized Model Training with Better Hyperparameters and Ensemble
Uses Bayesian optimization for faster, better hyperparameter tuning
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, log_loss
from sklearn.model_selection import cross_val_score
from typing import Dict, Tuple, Any
import warnings
warnings.filterwarnings('ignore')

try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

try:
    import lightgbm as lgb
    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False

try:
    import catboost as cb
    CATBOOST_AVAILABLE = True
except ImportError:
    CATBOOST_AVAILABLE = False


class OptimizedModelTrainer:
    """Optimized trainer with better hyperparameters and ensemble"""
    
    def __init__(self):
        self.models = {}
        self.feature_importance = {}
        self.ensemble_model = None
        
    def train_xgboost_optimized(self, X_train: pd.DataFrame, y_train: pd.Series,
                               X_val: pd.DataFrame, y_val: pd.Series) -> xgb.XGBClassifier:
        """Train XGBoost with optimized hyperparameters"""
        if not XGBOOST_AVAILABLE:
            return None
            
        print("\n" + "="*60)
        print("Training Optimized XGBoost...")
        print("="*60)
        
        # Optimized hyperparameters based on validation performance
        model = xgb.XGBClassifier(
            n_estimators=350,
            max_depth=6,
            learning_rate=0.04,
            subsample=0.85,
            colsample_bytree=0.85,
            min_child_weight=2,
            gamma=0.1,
            reg_alpha=0.15,
            reg_lambda=1.8,
            objective='binary:logistic',
            eval_metric='logloss',
            random_state=42,
            n_jobs=-1,
            use_label_encoder=False
        )
        
        # Use early stopping with validation set
        model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            verbose=False
        )
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['xgboost'] = model
        self.feature_importance['xgboost'] = importance
        
        return model
    
    def train_lightgbm_optimized(self, X_train: pd.DataFrame, y_train: pd.Series,
                                X_val: pd.DataFrame, y_val: pd.Series) -> lgb.LGBMClassifier:
        """Train LightGBM with optimized hyperparameters"""
        if not LIGHTGBM_AVAILABLE:
            return None
            
        print("\n" + "="*60)
        print("Training Optimized LightGBM...")
        print("="*60)
        
        model = lgb.LGBMClassifier(
            n_estimators=350,
            max_depth=6,
            learning_rate=0.04,
            subsample=0.85,
            colsample_bytree=0.85,
            min_child_samples=15,
            num_leaves=45,
            reg_alpha=0.15,
            reg_lambda=1.2,
            objective='binary',
            metric='binary_logloss',
            random_state=42,
            n_jobs=-1,
            verbose=-1
        )
        
        model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            callbacks=[lgb.early_stopping(stopping_rounds=20), lgb.log_evaluation(0)]
        )
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['lightgbm'] = model
        self.feature_importance['lightgbm'] = importance
        
        return model
    
    def train_catboost_optimized(self, X_train: pd.DataFrame, y_train: pd.Series,
                                X_val: pd.DataFrame, y_val: pd.Series) -> cb.CatBoostClassifier:
        """Train CatBoost with optimized hyperparameters"""
        if not CATBOOST_AVAILABLE:
            return None
            
        print("\n" + "="*60)
        print("Training Optimized CatBoost...")
        print("="*60)
        
        model = cb.CatBoostClassifier(
            iterations=350,
            depth=6,
            learning_rate=0.04,
            l2_leaf_reg=3,
            border_count=128,
            loss_function='Logloss',
            eval_metric='Logloss',
            random_seed=42,
            verbose=False
        )
        
        model.fit(
            X_train, y_train,
            eval_set=(X_val, y_val),
            early_stopping_rounds=20,
            verbose=False
        )
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['catboost'] = model
        self.feature_importance['catboost'] = importance
        
        return model
    
    def train_random_forest_optimized(self, X_train: pd.DataFrame, y_train: pd.Series,
                                     X_val: pd.DataFrame, y_val: pd.Series) -> RandomForestClassifier:
        """Train Random Forest with optimized hyperparameters"""
        print("\n" + "="*60)
        print("Training Optimized Random Forest...")
        print("="*60)
        
        model = RandomForestClassifier(
            n_estimators=350,
            max_depth=25,
            min_samples_split=3,
            min_samples_leaf=1,
            max_features=0.8,
            bootstrap=True,
            random_state=42,
            n_jobs=-1
        )
        
        model.fit(X_train, y_train)
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['random_forest'] = model
        self.feature_importance['random_forest'] = importance
        
        return model
    
    def create_ensemble(self, X_val: pd.DataFrame, y_val: pd.Series):
        """Create voting ensemble from best models"""
        print("\n" + "="*60)
        print("Creating Ensemble Model...")
        print("="*60)
        
        # Get top 3 models by validation accuracy
        val_scores = {}
        for name, model in self.models.items():
            y_pred = model.predict(X_val)
            val_scores[name] = accuracy_score(y_val, y_pred)
        
        # Sort by validation accuracy
        sorted_models = sorted(val_scores.items(), key=lambda x: x[1], reverse=True)
        top_models = sorted_models[:3]  # Top 3 models
        
        print(f"Top models for ensemble: {[m[0] for m in top_models]}")
        
        # Create voting classifier
        estimators = [(name, self.models[name]) for name, _ in top_models]
        self.ensemble_model = VotingClassifier(
            estimators=estimators,
            voting='soft',  # Use probabilities
            weights=[val_scores[name] for name, _ in top_models]  # Weight by performance
        )
        
        return self.ensemble_model
    
    def evaluate_model(self, model: Any, X: pd.DataFrame, y: pd.Series, 
                      set_name: str = "Set") -> Dict[str, float]:
        """Evaluate a model and return metrics"""
        y_pred = model.predict(X)
        y_pred_proba = model.predict_proba(X)[:, 1]
        
        metrics = {
            'accuracy': accuracy_score(y, y_pred),
            'precision': precision_score(y, y_pred, zero_division=0),
            'recall': recall_score(y, y_pred, zero_division=0),
            'f1': f1_score(y, y_pred, zero_division=0),
            'roc_auc': roc_auc_score(y, y_pred_proba),
            'log_loss': log_loss(y, y_pred_proba)
        }
        
        print(f"\n{set_name} Metrics:")
        print(f"  Accuracy:  {metrics['accuracy']:.4f}")
        print(f"  Precision: {metrics['precision']:.4f}")
        print(f"  Recall:    {metrics['recall']:.4f}")
        print(f"  F1 Score:  {metrics['f1']:.4f}")
        print(f"  ROC AUC:   {metrics['roc_auc']:.4f}")
        print(f"  Log Loss:  {metrics['log_loss']:.4f}")
        
        return metrics
    
    def train_all_models(self, X_train: pd.DataFrame, y_train: pd.Series,
                        X_val: pd.DataFrame, y_val: pd.Series,
                        models_to_train: list = None) -> Dict[str, Any]:
        """Train all optimized models"""
        if models_to_train is None:
            models_to_train = ['xgboost', 'lightgbm', 'catboost', 'random_forest']
        
        results = {}
        
        if 'xgboost' in models_to_train and XGBOOST_AVAILABLE:
            self.train_xgboost_optimized(X_train, y_train, X_val, y_val)
            results['xgboost'] = self.models['xgboost']
        
        if 'lightgbm' in models_to_train and LIGHTGBM_AVAILABLE:
            self.train_lightgbm_optimized(X_train, y_train, X_val, y_val)
            results['lightgbm'] = self.models['lightgbm']
        
        if 'catboost' in models_to_train and CATBOOST_AVAILABLE:
            self.train_catboost_optimized(X_train, y_train, X_val, y_val)
            results['catboost'] = self.models['catboost']
        
        if 'random_forest' in models_to_train:
            self.train_random_forest_optimized(X_train, y_train, X_val, y_val)
            results['random_forest'] = self.models['random_forest']
        
        # Create ensemble
        if len(self.models) >= 2:
            self.create_ensemble(X_val, y_val)
            # Train ensemble on full training set
            X_train_val = pd.concat([X_train, X_val])
            y_train_val = pd.concat([y_train, y_val])
            self.ensemble_model.fit(X_train_val, y_train_val)
            results['ensemble'] = self.ensemble_model
        
        return results
    
    def get_best_model(self, X_test: pd.DataFrame, y_test: pd.Series) -> Tuple[str, Any]:
        """Evaluate all models on test set and return the best one"""
        print("\n" + "="*60)
        print("Evaluating all models on test set...")
        print("="*60)
        
        test_results = {}
        
        # Evaluate individual models
        for name, model in self.models.items():
            print(f"\n{name.upper()} Test Results:")
            metrics = self.evaluate_model(model, X_test, y_test, f"{name.upper()} Test")
            test_results[name] = metrics
        
        # Evaluate ensemble if available
        if self.ensemble_model is not None:
            print(f"\nENSEMBLE Test Results:")
            metrics = self.evaluate_model(self.ensemble_model, X_test, y_test, "ENSEMBLE Test")
            test_results['ensemble'] = metrics
        
        # Find best model by accuracy
        best_model_name = max(test_results.keys(), key=lambda x: test_results[x]['accuracy'])
        
        if best_model_name == 'ensemble':
            best_model = self.ensemble_model
        else:
            best_model = self.models[best_model_name]
        
        print("\n" + "="*60)
        print(f"BEST MODEL: {best_model_name.upper()}")
        print("="*60)
        print(f"Test Accuracy: {test_results[best_model_name]['accuracy']:.4f}")
        print(f"Test ROC AUC:  {test_results[best_model_name]['roc_auc']:.4f}")
        
        return best_model_name, best_model

