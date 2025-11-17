"""
Ultimate Model Training with Stacking, Feature Selection, and Better Regularization
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, VotingClassifier, StackingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.feature_selection import SelectKBest, f_classif, mutual_info_classif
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


class UltimateModelTrainer:
    """Ultimate trainer with stacking, feature selection, and regularization"""
    
    def __init__(self):
        self.models = {}
        self.feature_importance = {}
        self.ensemble_model = None
        self.stacking_model = None
        self.selected_features = None
        self.feature_selector = None
        
    def select_features(self, X_train: pd.DataFrame, y_train: pd.Series,
                       X_val: pd.DataFrame, X_test: pd.DataFrame,
                       k: int = None) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Select best features using mutual information"""
        print("\n" + "="*60)
        print("FEATURE SELECTION")
        print("="*60)
        
        if k is None:
            # Select top 70% of features
            k = max(int(X_train.shape[1] * 0.7), 50)
        
        print(f"Selecting top {k} features from {X_train.shape[1]} total features...")
        
        # Use mutual information for feature selection
        self.feature_selector = SelectKBest(score_func=mutual_info_classif, k=k)
        X_train_selected = pd.DataFrame(
            self.feature_selector.fit_transform(X_train, y_train),
            columns=X_train.columns[self.feature_selector.get_support()],
            index=X_train.index
        )
        
        # Get feature scores
        feature_scores = pd.DataFrame({
            'feature': X_train.columns,
            'score': self.feature_selector.scores_
        }).sort_values('score', ascending=False)
        
        print(f"Selected {len(X_train_selected.columns)} features")
        print("\nTop 10 selected features:")
        print(feature_scores.head(10).to_string(index=False))
        
        self.selected_features = X_train_selected.columns.tolist()
        
        # Apply to validation and test sets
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
    
    def train_xgboost_ultimate(self, X_train: pd.DataFrame, y_train: pd.Series,
                              X_val: pd.DataFrame, y_val: pd.Series) -> xgb.XGBClassifier:
        """Train XGBoost with strong regularization"""
        if not XGBOOST_AVAILABLE:
            return None
            
        print("\n" + "="*60)
        print("Training Ultimate XGBoost (with regularization)...")
        print("="*60)
        
        model = xgb.XGBClassifier(
            n_estimators=400,
            max_depth=5,  # Reduced depth for regularization
            learning_rate=0.03,  # Lower learning rate
            subsample=0.8,
            colsample_bytree=0.8,
            min_child_weight=3,
            gamma=0.2,  # Increased for regularization
            reg_alpha=0.3,  # L1 regularization
            reg_lambda=2.0,  # L2 regularization
            objective='binary:logistic',
            eval_metric='logloss',
            random_state=42,
            n_jobs=-1,
            use_label_encoder=False
        )
        
        model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['xgboost'] = model
        self.feature_importance['xgboost'] = importance
        
        return model
    
    def train_lightgbm_ultimate(self, X_train: pd.DataFrame, y_train: pd.Series,
                               X_val: pd.DataFrame, y_val: pd.Series) -> lgb.LGBMClassifier:
        """Train LightGBM with strong regularization"""
        if not LIGHTGBM_AVAILABLE:
            return None
            
        print("\n" + "="*60)
        print("Training Ultimate LightGBM (with regularization)...")
        print("="*60)
        
        model = lgb.LGBMClassifier(
            n_estimators=400,
            max_depth=5,
            learning_rate=0.03,
            subsample=0.8,
            colsample_bytree=0.8,
            min_child_samples=20,
            num_leaves=31,  # Reduced for regularization
            reg_alpha=0.3,
            reg_lambda=2.0,
            objective='binary',
            metric='binary_logloss',
            random_state=42,
            n_jobs=-1,
            verbose=-1
        )
        
        model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            callbacks=[lgb.early_stopping(stopping_rounds=30), lgb.log_evaluation(0)]
        )
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['lightgbm'] = model
        self.feature_importance['lightgbm'] = importance
        
        return model
    
    def train_catboost_ultimate(self, X_train: pd.DataFrame, y_train: pd.Series,
                               X_val: pd.DataFrame, y_val: pd.Series) -> cb.CatBoostClassifier:
        """Train CatBoost with strong regularization"""
        if not CATBOOST_AVAILABLE:
            return None
            
        print("\n" + "="*60)
        print("Training Ultimate CatBoost (with regularization)...")
        print("="*60)
        
        model = cb.CatBoostClassifier(
            iterations=400,
            depth=5,
            learning_rate=0.03,
            l2_leaf_reg=5,  # Increased regularization
            border_count=128,
            loss_function='Logloss',
            eval_metric='Logloss',
            random_seed=42,
            verbose=False
        )
        
        model.fit(
            X_train, y_train,
            eval_set=(X_val, y_val),
            early_stopping_rounds=30,
            verbose=False
        )
        
        importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        self.models['catboost'] = model
        self.feature_importance['catboost'] = importance
        
        return model
    
    def train_random_forest_ultimate(self, X_train: pd.DataFrame, y_train: pd.Series,
                                    X_val: pd.DataFrame, y_val: pd.Series) -> RandomForestClassifier:
        """Train Random Forest with regularization"""
        print("\n" + "="*60)
        print("Training Ultimate Random Forest (with regularization)...")
        print("="*60)
        
        model = RandomForestClassifier(
            n_estimators=300,
            max_depth=20,  # Reduced for regularization
            min_samples_split=5,
            min_samples_leaf=2,
            max_features=0.7,  # Reduced feature sampling
            bootstrap=True,
            max_samples=0.8,  # Bootstrap sampling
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
    
    def create_stacking_ensemble(self, X_train: pd.DataFrame, y_train: pd.Series,
                                X_val: pd.DataFrame, y_val: pd.Series):
        """Create stacking ensemble with meta-learner"""
        print("\n" + "="*60)
        print("Creating Stacking Ensemble...")
        print("="*60)
        
        # Get base estimators
        base_estimators = [
            ('xgboost', self.models['xgboost']),
            ('lightgbm', self.models['lightgbm']),
            ('catboost', self.models['catboost']),
            ('random_forest', self.models['random_forest'])
        ]
        
        # Meta-learner (Logistic Regression)
        meta_learner = LogisticRegression(
            C=0.1,  # Regularization
            max_iter=1000,
            random_state=42
        )
        
        # Create stacking classifier
        self.stacking_model = StackingClassifier(
            estimators=base_estimators,
            final_estimator=meta_learner,
            cv=3,  # Cross-validation for meta-features
            stack_method='predict_proba',
            n_jobs=-1
        )
        
        # Train on combined train+val
        X_combined = pd.concat([X_train, X_val])
        y_combined = pd.concat([y_train, y_val])
        
        print("Training stacking ensemble...")
        self.stacking_model.fit(X_combined, y_combined)
        
        return self.stacking_model
    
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
                        X_test: pd.DataFrame, y_test: pd.Series,
                        models_to_train: list = None, use_feature_selection: bool = True) -> Dict[str, Any]:
        """Train all models with feature selection"""
        if models_to_train is None:
            models_to_train = ['xgboost', 'lightgbm', 'catboost', 'random_forest']
        
        # Feature selection
        if use_feature_selection:
            X_train, X_val, X_test = self.select_features(X_train, y_train, X_val, X_test)
        
        results = {}
        
        if 'xgboost' in models_to_train and XGBOOST_AVAILABLE:
            self.train_xgboost_ultimate(X_train, y_train, X_val, y_val)
            results['xgboost'] = self.models['xgboost']
        
        if 'lightgbm' in models_to_train and LIGHTGBM_AVAILABLE:
            self.train_lightgbm_ultimate(X_train, y_train, X_val, y_val)
            results['lightgbm'] = self.models['lightgbm']
        
        if 'catboost' in models_to_train and CATBOOST_AVAILABLE:
            self.train_catboost_ultimate(X_train, y_train, X_val, y_val)
            results['catboost'] = self.models['catboost']
        
        if 'random_forest' in models_to_train:
            self.train_random_forest_ultimate(X_train, y_train, X_val, y_val)
            results['random_forest'] = self.models['random_forest']
        
        # Create stacking ensemble
        if len(self.models) >= 2:
            self.create_stacking_ensemble(X_train, y_train, X_val, y_val)
            results['stacking'] = self.stacking_model
        
        return results, X_train, X_val, X_test
    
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
        
        # Evaluate stacking if available
        if self.stacking_model is not None:
            print(f"\nSTACKING Test Results:")
            metrics = self.evaluate_model(self.stacking_model, X_test, y_test, "STACKING Test")
            test_results['stacking'] = metrics
        
        # Find best model by accuracy
        best_model_name = max(test_results.keys(), key=lambda x: test_results[x]['accuracy'])
        
        if best_model_name == 'stacking':
            best_model = self.stacking_model
        else:
            best_model = self.models[best_model_name]
        
        print("\n" + "="*60)
        print(f"BEST MODEL: {best_model_name.upper()}")
        print("="*60)
        print(f"Test Accuracy: {test_results[best_model_name]['accuracy']:.4f}")
        print(f"Test ROC AUC:  {test_results[best_model_name]['roc_auc']:.4f}")
        
        return best_model_name, best_model

