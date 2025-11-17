"""
Improved Model Training Module for UFC Fight Prediction Pipeline
Includes: Better regularization, early stopping, ROC AUC scoring, stacking ensemble
"""

import numpy as np
from utils.logger import get_logger
logger = get_logger(__name__)
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, StackingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, log_loss, roc_curve
from sklearn.model_selection import TimeSeriesSplit, RandomizedSearchCV
from sklearn.feature_selection import SelectFromModel
from sklearn.calibration import CalibratedClassifierCV
import xgboost as xgb
import lightgbm as lgb
import catboost as cb
from typing import Dict, Tuple, Any
import warnings
warnings.filterwarnings('ignore')

# Try to import Bayesian optimization, fallback to random search
try:
    from skopt import BayesSearchCV
    from skopt.space import Real, Integer
    BAYESIAN_AVAILABLE = True
except ImportError:
    BAYESIAN_AVAILABLE = False
    logger.info("Warning: scikit-optimize not available. Using RandomizedSearchCV instead.")


class ModelTrainer:
    """Handles model training with improved techniques"""
    
    def __init__(self):
        self.models = {}
        self.best_params = {}
        self.feature_importance = {}
        self.feature_selector = None
        self.optimal_threshold = 0.5
        
    def time_series_cv(self, n_splits: int = 5):
        """Create time series cross-validator"""
        return TimeSeriesSplit(n_splits=n_splits)
    
    def train_xgboost(self, X_train: pd.DataFrame, y_train: pd.Series,
                     X_val: pd.DataFrame, y_val: pd.Series,
                     n_iter: int = 50) -> xgb.XGBClassifier:
        """Train XGBoost with improved regularization and early stopping"""
        logger.info("\n" + "="*60)
        logger.info("Training XGBoost (Improved)...")
        logger.info("="*60)
        
        # Improved parameter grid with STRONGER regularization to reduce overfitting
        param_grid = {
            'n_estimators': [150, 200, 250],  # Fewer trees
            'max_depth': [2, 3, 4],  # Shallower trees (reduced from 3-5)
            'learning_rate': [0.01, 0.05, 0.1],
            'subsample': [0.6, 0.7, 0.8],  # More aggressive (reduced from 0.7-0.9)
            'colsample_bytree': [0.6, 0.7, 0.8],  # More aggressive (reduced from 0.7-0.9)
            'min_child_weight': [5, 7, 10],  # Higher = more conservative (increased from 3-7)
            'gamma': [0.2, 0.3, 0.5],  # Higher gamma = more regularization
            'reg_alpha': [1.0, 2.0, 3.0],  # L1 regularization (increased from 0.5-2.0)
            'reg_lambda': [3.0, 5.0, 7.0],  # L2 regularization (increased from 2.0-5.0)
        }
        
        base_model = xgb.XGBClassifier(
            objective='binary:logistic',
            eval_metric='logloss',
            random_state=42,
            n_jobs=-1,
            use_label_encoder=False
        )
        
        # Use Bayesian optimization if available, otherwise random search
        tscv = self.time_series_cv(n_splits=3)
        
        if BAYESIAN_AVAILABLE:
            # Bayesian optimization - more efficient hyperparameter search
            search_space = {
                'n_estimators': Integer(150, 250),  # Fewer trees
                'max_depth': Integer(2, 4),  # Shallower trees
                'learning_rate': Real(0.01, 0.1, prior='log-uniform'),
                'subsample': Real(0.6, 0.8),  # More aggressive
                'colsample_bytree': Real(0.6, 0.8),  # More aggressive
                'min_child_weight': Integer(5, 10),  # Higher = more conservative
                'gamma': Real(0.2, 0.5),  # Higher gamma
                'reg_alpha': Real(1.0, 3.0),  # Higher L1 regularization
                'reg_lambda': Real(3.0, 7.0),  # Higher L2 regularization
            }
            search = BayesSearchCV(
                base_model,
                search_space,
                n_iter=n_iter,
                cv=tscv,
                scoring='roc_auc',
                n_jobs=1,
                random_state=42,
                verbose=1
            )
            logger.info("Using Bayesian optimization (BayesSearchCV)...")
        else:
            # Fallback to random search
            search = RandomizedSearchCV(
                base_model,
                param_grid,
                n_iter=n_iter,
                cv=tscv,
                scoring='roc_auc',
                n_jobs=1,
                random_state=42,
                verbose=1
            )
            logger.info("Using RandomizedSearchCV...")
        
        logger.info("Starting hyperparameter search with {n_iter} iterations...")
        search.fit(X_train, y_train)
        logger.info("Hyperparameter search completed!")
        
        logger.info("Best XGBoost params: {search.best_params_}")
        logger.info("Best XGBoost CV score: {search.best_score_:.4f}")
        
        # Train final model with early stopping
        best_params = search.best_params_.copy()
        best_params['objective'] = 'binary:logistic'
        best_params['eval_metric'] = 'logloss'
        best_params['random_state'] = 42
        best_params['n_jobs'] = -1
        best_params['use_label_encoder'] = False
        
        best_model = xgb.XGBClassifier(**best_params)
        # Early stopping for XGBoost - try both old and new API
        try:
            # New API (XGBoost >= 2.0) - More aggressive early stopping
            best_model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                callbacks=[xgb.callback.EarlyStopping(rounds=30, save_best=True)],  # Reduced from 50 to 30
                verbose=False
            )
        except (TypeError, AttributeError):
            # Fallback: train without early stopping if API not supported
            best_model.fit(X_train, y_train, verbose=False)
        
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
        """Train LightGBM with improved regularization and early stopping"""
        logger.info("\n" + "="*60)
        logger.info("Training LightGBM (Improved)...")
        logger.info("="*60)
        
        param_grid = {
            'n_estimators': [150, 200, 250],  # Fewer trees
            'max_depth': [2, 3, 4],  # Shallower trees
            'learning_rate': [0.01, 0.05, 0.1],
            'subsample': [0.6, 0.7, 0.8],  # More aggressive
            'colsample_bytree': [0.6, 0.7, 0.8],  # More aggressive
            'min_child_samples': [30, 50, 70],  # Higher = more conservative
            'reg_alpha': [1.0, 2.0, 3.0],  # Higher regularization
            'reg_lambda': [2.0, 3.0, 5.0],  # Higher regularization
            'num_leaves': [20, 31, 50],  # Fewer leaves = simpler model
        }
        
        base_model = lgb.LGBMClassifier(
            objective='binary',
            metric='binary_logloss',
            random_state=42,
            n_jobs=-1,
            verbose=-1
        )
        
        tscv = self.time_series_cv(n_splits=3)
        
        if BAYESIAN_AVAILABLE:
            search_space = {
                'n_estimators': Integer(150, 250),  # Fewer trees
                'max_depth': Integer(2, 4),  # Shallower trees
                'learning_rate': Real(0.01, 0.1, prior='log-uniform'),
                'subsample': Real(0.6, 0.8),  # More aggressive
                'colsample_bytree': Real(0.6, 0.8),  # More aggressive
                'min_child_samples': Integer(30, 70),  # Higher = more conservative
                'reg_alpha': Real(1.0, 3.0),  # Higher regularization
                'reg_lambda': Real(2.0, 5.0),  # Higher regularization
                'num_leaves': Integer(20, 50),  # Fewer leaves
            }
            search = BayesSearchCV(
                base_model,
                search_space,
                n_iter=n_iter,
                cv=tscv,
                scoring='roc_auc',
                n_jobs=1,
                random_state=42,
                verbose=1
            )
            logger.info("Using Bayesian optimization (BayesSearchCV)...")
        else:
            search = RandomizedSearchCV(
                base_model,
                param_grid,
                n_iter=n_iter,
                cv=tscv,
                scoring='roc_auc',
                n_jobs=1,
                random_state=42,
                verbose=1
            )
            logger.info("Using RandomizedSearchCV...")
        
        logger.info("Starting hyperparameter search with {n_iter} iterations...")
        search.fit(X_train, y_train)
        logger.info("Hyperparameter search completed!")
        
        logger.info("Best LightGBM params: {search.best_params_}")
        logger.info("Best LightGBM CV score: {search.best_score_:.4f}")
        
        best_params = search.best_params_.copy()
        best_params['objective'] = 'binary'
        best_params['metric'] = 'binary_logloss'
        best_params['random_state'] = 42
        best_params['n_jobs'] = -1
        best_params['verbose'] = -1
        
        best_model = lgb.LGBMClassifier(**best_params)
        best_model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            callbacks=[lgb.early_stopping(stopping_rounds=30), lgb.log_evaluation(0)]  # Reduced from 50 to 30
        )
        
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
        """Train CatBoost with improved regularization and early stopping"""
        logger.info("\n" + "="*60)
        logger.info("Training CatBoost (Improved)...")
        logger.info("="*60)
        
        param_grid = {
            'iterations': [150, 200, 250],  # Fewer iterations
            'depth': [2, 3, 4],  # Shallower trees
            'learning_rate': [0.01, 0.05, 0.1],
            'l2_leaf_reg': [5, 7, 10, 15],  # Higher regularization (increased from 3-10)
            'border_count': [32, 64],
            'bagging_temperature': [0, 0.5],
            'random_strength': [0, 0.5],
        }
        
        base_model = cb.CatBoostClassifier(
            loss_function='Logloss',
            eval_metric='Logloss',
            random_state=42,
            verbose=False
        )
        
        tscv = self.time_series_cv(n_splits=3)
        
        if BAYESIAN_AVAILABLE:
            search_space = {
                'iterations': Integer(150, 250),  # Fewer iterations
                'depth': Integer(2, 4),  # Shallower trees
                'learning_rate': Real(0.01, 0.1, prior='log-uniform'),
                'l2_leaf_reg': Integer(5, 15),  # Higher regularization
                'border_count': Integer(32, 64),
                'bagging_temperature': Real(0, 0.5),
                'random_strength': Real(0, 0.5),
            }
            search = BayesSearchCV(
                base_model,
                search_space,
                n_iter=n_iter,
                cv=tscv,
                scoring='roc_auc',
                n_jobs=1,
                random_state=42,
                verbose=1
            )
            logger.info("Using Bayesian optimization (BayesSearchCV)...")
        else:
            search = RandomizedSearchCV(
                base_model,
                param_grid,
                n_iter=n_iter,
                cv=tscv,
                scoring='roc_auc',
                n_jobs=1,
                random_state=42,
                verbose=1
            )
            logger.info("Using RandomizedSearchCV...")
        
        logger.info("Starting hyperparameter search with {n_iter} iterations...")
        search.fit(X_train, y_train)
        logger.info("Hyperparameter search completed!")
        
        logger.info("Best CatBoost params: {search.best_params_}")
        logger.info("Best CatBoost CV score: {search.best_score_:.4f}")
        
        best_params = search.best_params_.copy()
        best_params['loss_function'] = 'Logloss'
        best_params['eval_metric'] = 'Logloss'
        best_params['random_state'] = 42
        best_params['verbose'] = False
        
        best_model = cb.CatBoostClassifier(**best_params)
        best_model.fit(
            X_train, y_train,
            eval_set=(X_val, y_val),
            early_stopping_rounds=30,  # Reduced from 50 to 30
            verbose=False
        )
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': best_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['catboost'] = best_model
        self.best_params['catboost'] = search.best_params_
        self.feature_importance['catboost'] = importance
        
        return best_model
    
    def create_stacking_ensemble(self, X_train: pd.DataFrame, y_train: pd.Series,
                                 X_val: pd.DataFrame, y_val: pd.Series) -> StackingClassifier:
        """Create stacking ensemble using base models"""
        logger.info("\n" + "="*60)
        logger.info("Creating Stacking Ensemble...")
        logger.info("="*60)
        
        # Get base models (should be trained first)
        base_estimators = []
        if 'xgboost' in self.models:
            base_estimators.append(('xgb', self.models['xgboost']))
        if 'lightgbm' in self.models:
            base_estimators.append(('lgb', self.models['lightgbm']))
        if 'catboost' in self.models:
            base_estimators.append(('cat', self.models['catboost']))
        
        if len(base_estimators) < 2:
            logger.info("Warning: Need at least 2 base models for stacking. Skipping...")
            return None
        
        # Meta-learner: XGBoost with stronger regularization to reduce overfitting
        meta_learner = xgb.XGBClassifier(
            n_estimators=50,  # Reduced from 100
            max_depth=2,  # Reduced from 3
            learning_rate=0.1,
            reg_alpha=1.0,  # Added L1 regularization
            reg_lambda=2.0,  # Added L2 regularization
            min_child_weight=5,  # Added for regularization
            subsample=0.8,  # Added for regularization
            random_state=42,
            n_jobs=-1,
            use_label_encoder=False
        )
        
        # Create stacking classifier
        # Use a simple integer for CV (TimeSeriesSplit doesn't work with stacking)
        # We'll use 3-fold CV but need to ensure it's compatible
        from sklearn.model_selection import KFold
        # Use KFold with shuffle=False to maintain temporal order as much as possible
        cv_fold = KFold(n_splits=3, shuffle=False)
        
        stacking_model = StackingClassifier(
            estimators=base_estimators,
            final_estimator=meta_learner,
            cv=cv_fold,
            stack_method='predict_proba',
            n_jobs=-1
        )
        
        # Train on combined train+val for final model
        X_combined = pd.concat([X_train, X_val])
        y_combined = pd.concat([y_train, y_val])
        
        logger.info("Training stacking ensemble...")
        stacking_model.fit(X_combined, y_combined)
        
        self.models['stacking'] = stacking_model
        logger.info("Stacking ensemble created successfully!")
        
        return stacking_model
    
    def optimize_threshold(self, model: Any, X_val: pd.DataFrame, y_val: pd.Series) -> float:
        """Find optimal decision threshold (not always 0.5)"""
        y_pred_proba = model.predict_proba(X_val)[:, 1]
        fpr, tpr, thresholds = roc_curve(y_val, y_pred_proba)
        
        # Find threshold that maximizes TPR - FPR
        optimal_idx = np.argmax(tpr - fpr)
        optimal_threshold = thresholds[optimal_idx]
        
        self.optimal_threshold = optimal_threshold
        logger.info("Optimal threshold: {optimal_threshold:.4f} (default: 0.5)")
        
        return optimal_threshold
    
    def evaluate_model(self, model: Any, X: pd.DataFrame, y: pd.Series, 
                      set_name: str = "Set", use_optimal_threshold: bool = False) -> Dict[str, float]:
        """Evaluate a model and return metrics"""
        y_pred_proba = model.predict_proba(X)[:, 1]
        
        if use_optimal_threshold:
            y_pred = (y_pred_proba >= self.optimal_threshold).astype(int)
        else:
            y_pred = model.predict(X)
        
        metrics = {
            'accuracy': accuracy_score(y, y_pred),
            'precision': precision_score(y, y_pred, zero_division=0),
            'recall': recall_score(y, y_pred, zero_division=0),
            'f1': f1_score(y, y_pred, zero_division=0),
            'roc_auc': roc_auc_score(y, y_pred_proba),
            'log_loss': log_loss(y, y_pred_proba)
        }
        
        logger.info("\n{set_name} Metrics:")
        logger.info("  Accuracy:  {metrics['accuracy']:.4f}")
        logger.info("  Precision: {metrics['precision']:.4f}")
        logger.info("  Recall:    {metrics['recall']:.4f}")
        logger.info("  F1 Score:  {metrics['f1']:.4f}")
        logger.info("  ROC AUC:   {metrics['roc_auc']:.4f}")
        logger.info("  Log Loss:  {metrics['log_loss']:.4f}")
        if use_optimal_threshold:
            logger.info("  Threshold: {self.optimal_threshold:.4f}")
        
        return metrics
    
    def train_all_models(self, X_train: pd.DataFrame, y_train: pd.Series,
                        X_val: pd.DataFrame, y_val: pd.Series,
                        X_test: pd.DataFrame = None,
                        models_to_train: list = None,
                        use_feature_selection: bool = True,
                        use_stacking: bool = True) -> Tuple[Dict[str, Any], pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Train all models with improvements.
        models_to_train: list of model names to train ['xgboost', 'lightgbm', 'catboost']
        """
        if models_to_train is None:
            models_to_train = ['xgboost', 'lightgbm', 'catboost']
        
        # Optional: Feature selection (use first model for selection)
        if use_feature_selection and len(models_to_train) > 0:
            logger.info("\n" + "="*60)
            logger.info("FEATURE SELECTION")
            logger.info("="*60)
            first_model_name = models_to_train[0]
            if first_model_name == 'xgboost':
                temp_model = xgb.XGBClassifier(n_estimators=100, random_state=42, n_jobs=-1)
            elif first_model_name == 'lightgbm':
                temp_model = lgb.LGBMClassifier(n_estimators=100, random_state=42, verbose=-1)
            elif first_model_name == 'catboost':
                temp_model = cb.CatBoostClassifier(iterations=100, random_state=42, verbose=False)
            else:
                temp_model = None
            
            if temp_model:
                logger.info("Training temporary model for feature selection...")
                temp_model.fit(X_train, y_train)
                # More aggressive: keep only top 50% of features (was top 80%)
                threshold = np.percentile(temp_model.feature_importances_, 50)
                self.feature_selector = SelectFromModel(temp_model, threshold=threshold, prefit=True)
                
                selected_features = X_train.columns[self.feature_selector.get_support()]
                logger.info("Selected {len(selected_features)} features from {len(X_train.columns)} (top 50%)")
                
                X_train = X_train[selected_features]
                X_val = X_val[selected_features]
                if X_test is not None:
                    X_test = X_test[selected_features]
        
        # Train base models
        if 'xgboost' in models_to_train:
            self.train_xgboost(X_train, y_train, X_val, y_val)
        
        if 'lightgbm' in models_to_train:
            self.train_lightgbm(X_train, y_train, X_val, y_val)
        
        if 'catboost' in models_to_train:
            self.train_catboost(X_train, y_train, X_val, y_val)
        
        # Create stacking ensemble
        if use_stacking and len(self.models) >= 2:
            self.create_stacking_ensemble(X_train, y_train, X_val, y_val)
        
        # Optimize threshold on validation set
        if len(self.models) > 0:
            best_base_model = list(self.models.values())[0]
            self.optimize_threshold(best_base_model, X_val, y_val)
        
        return self.models, X_train, X_val, X_test if X_test is not None else X_val
    
    def get_best_model(self, X_test: pd.DataFrame, y_test: pd.Series) -> Tuple[str, Any]:
        """Evaluate all models on test set and return the best one"""
        logger.info("\n" + "="*60)
        logger.info("EVALUATING ALL MODELS ON TEST SET")
        logger.info("="*60)
        
        test_results = {}
        
        for name, model in self.models.items():
            logger.info("\n{name.upper()} Test Results:")
            metrics = self.evaluate_model(model, X_test, y_test, f"{name.upper()} Test")
            test_results[name] = metrics
        
        # Find best model by ROC AUC (better than accuracy for imbalanced data)
        best_model_name = max(test_results.keys(), key=lambda x: test_results[x]['roc_auc'])
        best_model = self.models[best_model_name]
        
        logger.info("\n" + "="*60)
        logger.info("BEST MODEL: {best_model_name.upper()}")
        logger.info("="*60)
        logger.info("Test Accuracy: {test_results[best_model_name]['accuracy']:.4f}")
        logger.info("Test ROC AUC:  {test_results[best_model_name]['roc_auc']:.4f}")
        logger.info("Test F1 Score: {test_results[best_model_name]['f1']:.4f}")
        
        return best_model_name, best_model

