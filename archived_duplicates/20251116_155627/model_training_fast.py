"""
Fast Model Training Module - Uses sensible defaults instead of extensive hyperparameter tuning
Much faster while still achieving good performance
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, log_loss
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


class FastModelTrainer:
    """Fast model trainer using sensible defaults"""
    
    def __init__(self):
        self.models = {}
        self.feature_importance = {}
        
    def train_xgboost(self, X_train: pd.DataFrame, y_train: pd.Series,
                     X_val: pd.DataFrame, y_val: pd.Series) -> xgb.XGBClassifier:
        """Train XGBoost with sensible defaults"""
        if not XGBOOST_AVAILABLE:
            print("XGBoost not available, skipping...")
            return None
            
        print("\n" + "="*60)
        print("Training XGBoost (fast mode)...")
        print("="*60)
        
        model = xgb.XGBClassifier(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            min_child_weight=3,
            objective='binary:logistic',
            eval_metric='logloss',
            random_state=42,
            n_jobs=-1,
            use_label_encoder=False
        )
        
        print("Training model...")
        model.fit(X_train, y_train)
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['xgboost'] = model
        self.feature_importance['xgboost'] = importance
        
        return model
    
    def train_lightgbm(self, X_train: pd.DataFrame, y_train: pd.Series,
                      X_val: pd.DataFrame, y_val: pd.Series) -> lgb.LGBMClassifier:
        """Train LightGBM with sensible defaults"""
        if not LIGHTGBM_AVAILABLE:
            print("LightGBM not available, skipping...")
            return None
            
        print("\n" + "="*60)
        print("Training LightGBM (fast mode)...")
        print("="*60)
        
        model = lgb.LGBMClassifier(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            min_child_samples=20,
            num_leaves=31,
            objective='binary',
            metric='binary_logloss',
            random_state=42,
            n_jobs=-1,
            verbose=-1
        )
        
        print("Training model...")
        model.fit(X_train, y_train)
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['lightgbm'] = model
        self.feature_importance['lightgbm'] = importance
        
        return model
    
    def train_catboost(self, X_train: pd.DataFrame, y_train: pd.Series,
                      X_val: pd.DataFrame, y_val: pd.Series) -> cb.CatBoostClassifier:
        """Train CatBoost with sensible defaults"""
        if not CATBOOST_AVAILABLE:
            print("CatBoost not available, skipping...")
            return None
            
        print("\n" + "="*60)
        print("Training CatBoost (fast mode)...")
        print("="*60)
        
        model = cb.CatBoostClassifier(
            iterations=200,
            depth=5,
            learning_rate=0.1,
            l2_leaf_reg=3,
            loss_function='Logloss',
            eval_metric='Logloss',
            random_state=42,
            verbose=False
        )
        
        print("Training model...")
        model.fit(X_train, y_train)
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['catboost'] = model
        self.feature_importance['catboost'] = importance
        
        return model
    
    def train_random_forest(self, X_train: pd.DataFrame, y_train: pd.Series,
                           X_val: pd.DataFrame, y_val: pd.Series) -> RandomForestClassifier:
        """Train Random Forest with sensible defaults"""
        print("\n" + "="*60)
        print("Training Random Forest (fast mode)...")
        print("="*60)
        
        model = RandomForestClassifier(
            n_estimators=200,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            max_features='sqrt',
            random_state=42,
            n_jobs=-1
        )
        
        print("Training model...")
        model.fit(X_train, y_train)
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['random_forest'] = model
        self.feature_importance['random_forest'] = importance
        
        return model
    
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
        """Train all models"""
        if models_to_train is None:
            models_to_train = ['xgboost', 'lightgbm', 'catboost', 'random_forest']
        
        results = {}
        
        if 'xgboost' in models_to_train and XGBOOST_AVAILABLE:
            self.train_xgboost(X_train, y_train, X_val, y_val)
            results['xgboost'] = self.models['xgboost']
        
        if 'lightgbm' in models_to_train and LIGHTGBM_AVAILABLE:
            self.train_lightgbm(X_train, y_train, X_val, y_val)
            results['lightgbm'] = self.models['lightgbm']
        
        if 'catboost' in models_to_train and CATBOOST_AVAILABLE:
            self.train_catboost(X_train, y_train, X_val, y_val)
            results['catboost'] = self.models['catboost']
        
        if 'random_forest' in models_to_train:
            self.train_random_forest(X_train, y_train, X_val, y_val)
            results['random_forest'] = self.models['random_forest']
        
        return results
    
    def get_best_model(self, X_test: pd.DataFrame, y_test: pd.Series) -> Tuple[str, Any]:
        """Evaluate all models on test set and return the best one"""
        print("\n" + "="*60)
        print("Evaluating all models on test set...")
        print("="*60)
        
        test_results = {}
        
        for name, model in self.models.items():
            print(f"\n{name.upper()} Test Results:")
            metrics = self.evaluate_model(model, X_test, y_test, f"{name.upper()} Test")
            test_results[name] = metrics
        
        # Find best model by accuracy
        best_model_name = max(test_results.keys(), key=lambda x: test_results[x]['accuracy'])
        best_model = self.models[best_model_name]
        
        print("\n" + "="*60)
        print(f"BEST MODEL: {best_model_name.upper()}")
        print("="*60)
        print(f"Test Accuracy: {test_results[best_model_name]['accuracy']:.4f}")
        print(f"Test ROC AUC:  {test_results[best_model_name]['roc_auc']:.4f}")
        
        return best_model_name, best_model





