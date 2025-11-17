"""
Model Training Module for UFC Fight Prediction Pipeline
Includes multiple algorithms with hyperparameter tuning and cross-validation
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, log_loss
from sklearn.model_selection import TimeSeriesSplit, RandomizedSearchCV
import xgboost as xgb
import lightgbm as lgb
import catboost as cb
from typing import Dict, Tuple, Any
import warnings
warnings.filterwarnings('ignore')


class ModelTrainer:
    """Handles model training, hyperparameter tuning, and evaluation"""
    
    def __init__(self):
        self.models = {}
        self.best_params = {}
        self.feature_importance = {}
        
    def time_series_cv(self, n_splits: int = 5):
        """Create time series cross-validator"""
        return TimeSeriesSplit(n_splits=n_splits)
    
    def train_xgboost(self, X_train: pd.DataFrame, y_train: pd.Series,
                     X_val: pd.DataFrame, y_val: pd.Series,
                     n_iter: int = 50) -> xgb.XGBClassifier:
        """Train XGBoost with hyperparameter tuning"""
        print("\n" + "="*60)
        print("Training XGBoost...")
        print("="*60)
        
        # Parameter grid
        param_grid = {
            'n_estimators': [100, 200, 300, 500],
            'max_depth': [3, 4, 5, 6, 7],
            'learning_rate': [0.01, 0.05, 0.1, 0.2],
            'subsample': [0.8, 0.9, 1.0],
            'colsample_bytree': [0.8, 0.9, 1.0],
            'min_child_weight': [1, 3, 5],
            'gamma': [0, 0.1, 0.2],
            'reg_alpha': [0, 0.1, 0.5],
            'reg_lambda': [1, 1.5, 2]
        }
        
        # Base model
        base_model = xgb.XGBClassifier(
            objective='binary:logistic',
            eval_metric='logloss',
            random_state=42,
            n_jobs=-1,
            use_label_encoder=False
        )
        
        # Randomized search with time series CV
        tscv = self.time_series_cv(n_splits=3)
        search = RandomizedSearchCV(
            base_model,
            param_grid,
            n_iter=n_iter,
            cv=tscv,
            scoring='accuracy',
            n_jobs=1,  # Use 1 job to avoid issues and show progress
            random_state=42,
            verbose=2  # More verbose output
        )
        
        print(f"Starting hyperparameter search with {n_iter} iterations...")
        search.fit(X_train, y_train)
        print("Hyperparameter search completed!")
        
        print(f"Best XGBoost params: {search.best_params_}")
        print(f"Best XGBoost CV score: {search.best_score_:.4f}")
        
        # Train final model on full training set
        best_model = search.best_estimator_
        best_model.fit(X_train, y_train)
        
        # Feature importance
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': best_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['xgboost'] = best_model
        self.best_params['xgboost'] = search.best_params_
        self.feature_importance['xgboost'] = importance
        
        return best_model
    
    def train_lightgbm(self, X_train: pd.DataFrame, y_train: pd.Series,
                      X_val: pd.DataFrame, y_val: pd.Series,
                      n_iter: int = 50) -> lgb.LGBMClassifier:
        """Train LightGBM with hyperparameter tuning"""
        print("\n" + "="*60)
        print("Training LightGBM...")
        print("="*60)
        
        param_grid = {
            'n_estimators': [100, 200, 300, 500],
            'max_depth': [3, 4, 5, 6, 7, -1],
            'learning_rate': [0.01, 0.05, 0.1, 0.2],
            'subsample': [0.8, 0.9, 1.0],
            'colsample_bytree': [0.8, 0.9, 1.0],
            'min_child_samples': [10, 20, 30],
            'reg_alpha': [0, 0.1, 0.5],
            'reg_lambda': [0, 0.1, 0.5, 1],
            'num_leaves': [31, 50, 70, 100]
        }
        
        base_model = lgb.LGBMClassifier(
            objective='binary',
            metric='binary_logloss',
            random_state=42,
            n_jobs=-1,
            verbose=-1
        )
        
        tscv = self.time_series_cv(n_splits=3)
        search = RandomizedSearchCV(
            base_model,
            param_grid,
            n_iter=n_iter,
            cv=tscv,
            scoring='accuracy',
            n_jobs=1,  # Use 1 job to avoid issues and show progress
            random_state=42,
            verbose=2  # More verbose output
        )
        
        print(f"Starting hyperparameter search with {n_iter} iterations...")
        search.fit(X_train, y_train)
        print("Hyperparameter search completed!")
        
        print(f"Best LightGBM params: {search.best_params_}")
        print(f"Best LightGBM CV score: {search.best_score_:.4f}")
        
        best_model = search.best_estimator_
        best_model.fit(X_train, y_train)
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': best_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['lightgbm'] = best_model
        self.best_params['lightgbm'] = search.best_params_
        self.feature_importance['lightgbm'] = importance
        
        return best_model
    
    def train_catboost(self, X_train: pd.DataFrame, y_train: pd.Series,
                      X_val: pd.DataFrame, y_val: pd.Series,
                      n_iter: int = 50) -> cb.CatBoostClassifier:
        """Train CatBoost with hyperparameter tuning"""
        print("\n" + "="*60)
        print("Training CatBoost...")
        print("="*60)
        
        param_grid = {
            'iterations': [100, 200, 300, 500],
            'depth': [3, 4, 5, 6, 7],
            'learning_rate': [0.01, 0.05, 0.1, 0.2],
            'l2_leaf_reg': [1, 3, 5, 7],
            'border_count': [32, 64, 128],
            'bagging_temperature': [0, 0.5, 1],
            'random_strength': [0, 0.5, 1]
        }
        
        base_model = cb.CatBoostClassifier(
            loss_function='Logloss',
            eval_metric='Logloss',
            random_state=42,
            verbose=False
        )
        
        tscv = self.time_series_cv(n_splits=3)
        search = RandomizedSearchCV(
            base_model,
            param_grid,
            n_iter=n_iter,
            cv=tscv,
            scoring='accuracy',
            n_jobs=1,  # Use 1 job to avoid issues and show progress
            random_state=42,
            verbose=2  # More verbose output
        )
        
        print(f"Starting hyperparameter search with {n_iter} iterations...")
        search.fit(X_train, y_train)
        print("Hyperparameter search completed!")
        
        print(f"Best CatBoost params: {search.best_params_}")
        print(f"Best CatBoost CV score: {search.best_score_:.4f}")
        
        best_model = search.best_estimator_
        best_model.fit(X_train, y_train)
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': best_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['catboost'] = best_model
        self.best_params['catboost'] = search.best_params_
        self.feature_importance['catboost'] = importance
        
        return best_model
    
    def train_random_forest(self, X_train: pd.DataFrame, y_train: pd.Series,
                           X_val: pd.DataFrame, y_val: pd.Series,
                           n_iter: int = 30) -> RandomForestClassifier:
        """Train Random Forest with hyperparameter tuning"""
        print("\n" + "="*60)
        print("Training Random Forest...")
        print("="*60)
        
        param_grid = {
            'n_estimators': [100, 200, 300, 500],
            'max_depth': [10, 20, 30, None],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4],
            'max_features': ['sqrt', 'log2', None],
            'bootstrap': [True, False]
        }
        
        base_model = RandomForestClassifier(
            random_state=42,
            n_jobs=-1
        )
        
        tscv = self.time_series_cv(n_splits=3)
        search = RandomizedSearchCV(
            base_model,
            param_grid,
            n_iter=n_iter,
            cv=tscv,
            scoring='accuracy',
            n_jobs=1,  # Use 1 job to avoid issues and show progress
            random_state=42,
            verbose=2  # More verbose output
        )
        
        print(f"Starting hyperparameter search with {n_iter} iterations...")
        search.fit(X_train, y_train)
        print("Hyperparameter search completed!")
        
        print(f"Best Random Forest params: {search.best_params_}")
        print(f"Best Random Forest CV score: {search.best_score_:.4f}")
        
        best_model = search.best_estimator_
        best_model.fit(X_train, y_train)
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': best_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['random_forest'] = best_model
        self.best_params['random_forest'] = search.best_params_
        self.feature_importance['random_forest'] = importance
        
        return best_model
    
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
        """
        Train all models and return results.
        models_to_train: list of model names to train ['xgboost', 'lightgbm', 'catboost', 'random_forest']
        """
        if models_to_train is None:
            models_to_train = ['xgboost', 'lightgbm', 'catboost', 'random_forest']
        
        results = {}
        
        if 'xgboost' in models_to_train:
            self.train_xgboost(X_train, y_train, X_val, y_val)
            results['xgboost'] = self.models['xgboost']
        
        if 'lightgbm' in models_to_train:
            self.train_lightgbm(X_train, y_train, X_val, y_val)
            results['lightgbm'] = self.models['lightgbm']
        
        if 'catboost' in models_to_train:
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

