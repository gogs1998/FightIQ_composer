"""
Odds Imputation Model
Trains a model to predict missing betting odds based on fighter stats
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
import pickle
import os
import warnings
warnings.filterwarnings('ignore')


class OddsImputer:
    """Predicts missing betting odds using fighter statistics"""
    
    def __init__(self):
        self.f1_odds_model = None
        self.f2_odds_model = None
        self.feature_cols = None
        
    def prepare_odds_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare features for odds prediction.
        Uses fighter stats, rankings, and other pre-fight information.
        """
        features = pd.DataFrame(index=df.index)
        
        # Fighter 1 features
        features['f1_win_pct'] = df['f_1_fighter_w'] / (df['f_1_fighter_w'] + df['f_1_fighter_l'] + df['f_1_fighter_d'].fillna(0) + 1)
        features['f1_total_fights'] = df['f_1_fighter_w'] + df['f_1_fighter_l'] + df['f_1_fighter_d'].fillna(0)
        features['f1_slpm'] = df['f_1_fighter_SlpM'].fillna(0)
        features['f1_str_acc'] = df['f_1_fighter_Str_Acc'].fillna(0)
        features['f1_str_def'] = df['f_1_fighter_Str_Def'].fillna(0)
        features['f1_td_avg'] = df['f_1_fighter_TD_Avg'].fillna(0)
        features['f1_td_acc'] = df['f_1_fighter_TD_Acc'].fillna(0)
        features['f1_td_def'] = df['f_1_fighter_TD_Def'].fillna(0)
        features['f1_sub_avg'] = df['f_1_fighter_Sub_Avg'].fillna(0)
        
        # Fighter 2 features
        features['f2_win_pct'] = df['f_2_fighter_w'] / (df['f_2_fighter_w'] + df['f_2_fighter_l'] + df['f_2_fighter_d'].fillna(0) + 1)
        features['f2_total_fights'] = df['f_2_fighter_w'] + df['f_2_fighter_l'] + df['f_2_fighter_d'].fillna(0)
        features['f2_slpm'] = df['f_2_fighter_SlpM'].fillna(0)
        features['f2_str_acc'] = df['f_2_fighter_Str_Acc'].fillna(0)
        features['f2_str_def'] = df['f_2_fighter_Str_Def'].fillna(0)
        features['f2_td_avg'] = df['f_2_fighter_TD_Avg'].fillna(0)
        features['f2_td_acc'] = df['f_2_fighter_TD_Acc'].fillna(0)
        features['f2_td_def'] = df['f_2_fighter_TD_Def'].fillna(0)
        features['f2_sub_avg'] = df['f_2_fighter_Sub_Avg'].fillna(0)
        
        # Differences
        features['win_pct_diff'] = features['f1_win_pct'] - features['f2_win_pct']
        features['experience_diff'] = features['f1_total_fights'] - features['f2_total_fights']
        features['slpm_diff'] = features['f1_slpm'] - features['f2_slpm']
        features['str_acc_diff'] = features['f1_str_acc'] - features['f2_str_acc']
        features['str_def_diff'] = features['f1_str_def'] - features['f2_str_def']
        features['td_avg_diff'] = features['f1_td_avg'] - features['f2_td_avg']
        
        # Physical attributes
        features['height_diff'] = df['f_1_fighter_height_cm'].fillna(0) - df['f_2_fighter_height_cm'].fillna(0)
        features['reach_diff'] = df['f_1_fighter_reach_cm'].fillna(0) - df['f_2_fighter_reach_cm'].fillna(0)
        features['weight_diff'] = df['f_1_fighter_weight_lbs'].fillna(0) - df['f_2_fighter_weight_lbs'].fillna(0)
        
        # Rankings
        if 'f_1_ranking' in df.columns:
            f1_rank = df['f_1_ranking'].fillna(999)
            f2_rank = df['f_2_ranking'].fillna(999)
            features['f1_ranked'] = (f1_rank < 999).astype(int)
            features['f2_ranked'] = (f2_rank < 999).astype(int)
            features['ranking_diff'] = f2_rank - f1_rank
            features['f1_top5'] = (f1_rank <= 5).astype(int)
            features['f2_top5'] = (f2_rank <= 5).astype(int)
        
        # Fight context
        if 'title_fight' in df.columns:
            features['title_fight'] = df['title_fight'].fillna(0).astype(int)
        else:
            features['title_fight'] = 0
        
        # Fill any remaining NaN
        features = features.fillna(0)
        
        return features
    
    def train(self, df: pd.DataFrame):
        """
        Train odds prediction models on data with known odds
        """
        logger.info("Preparing features for odds prediction...")
        X = self.prepare_odds_features(df)
        self.feature_cols = X.columns.tolist()
        
        # Get odds (only use fights with both odds available)
        has_odds = df['f_1_odds'].notna() & df['f_2_odds'].notna()
        X_train = X[has_odds]
        y_f1 = pd.to_numeric(df.loc[has_odds, 'f_1_odds'], errors='coerce')
        y_f2 = pd.to_numeric(df.loc[has_odds, 'f_2_odds'], errors='coerce')
        
        logger.info("Training on {len(X_train)} fights with known odds...")
        
        # Remove any remaining NaN
        valid_mask = y_f1.notna() & y_f2.notna() & X_train.notna().all(axis=1)
        X_train = X_train[valid_mask]
        y_f1 = y_f1[valid_mask]
        y_f2 = y_f2[valid_mask]
        
        # Train Fighter 1 odds model
        logger.info("\nTraining Fighter 1 odds model...")
        self.f1_odds_model = RandomForestRegressor(
            n_estimators=200,
            max_depth=10,
            min_samples_split=5,
            random_state=42,
            n_jobs=-1
        )
        self.f1_odds_model.fit(X_train, y_f1)
        
        # Evaluate Fighter 1 model
        y_f1_pred = self.f1_odds_model.predict(X_train)
        mae_f1 = mean_absolute_error(y_f1, y_f1_pred)
        r2_f1 = r2_score(y_f1, y_f1_pred)
        logger.info("  MAE: {mae_f1:.3f}")
        logger.info("  R²: {r2_f1:.3f}")
        
        # Train Fighter 2 odds model
        logger.info("\nTraining Fighter 2 odds model...")
        self.f2_odds_model = RandomForestRegressor(
            n_estimators=200,
            max_depth=10,
            min_samples_split=5,
            random_state=42,
            n_jobs=-1
        )
        self.f2_odds_model.fit(X_train, y_f2)
        
        # Evaluate Fighter 2 model
        y_f2_pred = self.f2_odds_model.predict(X_train)
        mae_f2 = mean_absolute_error(y_f2, y_f2_pred)
        r2_f2 = r2_score(y_f2, y_f2_pred)
        logger.info("  MAE: {mae_f2:.3f}")
        logger.info("  R²: {r2_f2:.3f}")
        
        logger.info("\nOdds imputation models trained successfully!")
        
    def predict(self, df: pd.DataFrame) -> tuple:
        """
        Predict missing odds for fighters
        
        Returns:
            (f1_odds_predicted, f2_odds_predicted) - Series with predicted odds
        """
        if self.f1_odds_model is None or self.f2_odds_model is None:
            raise ValueError("Models not trained. Call train() first.")
        
        X = self.prepare_odds_features(df)
        
        # Ensure same columns as training
        for col in self.feature_cols:
            if col not in X.columns:
                X[col] = 0
        
        X = X[self.feature_cols]
        
        # Predict odds
        f1_odds_pred = pd.Series(self.f1_odds_model.predict(X), index=df.index)
        f2_odds_pred = pd.Series(self.f2_odds_model.predict(X), index=df.index)
        
        return f1_odds_pred, f2_odds_pred
    
    def impute_missing_odds(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Fill missing odds with predictions
        
        Returns:
            DataFrame with imputed odds
        """
        df_imputed = df.copy()
        
        # Get predictions
        f1_pred, f2_pred = self.predict(df)
        
        # Fill missing values
        df_imputed['f_1_odds'] = df_imputed['f_1_odds'].fillna(f1_pred)
        df_imputed['f_2_odds'] = df_imputed['f_2_odds'].fillna(f2_pred)
        
        return df_imputed
    
    def save(self, filepath: str):
        """Save the imputer models"""
        with open(filepath, 'wb') as f:
            pickle.dump({
                'f1_model': self.f1_odds_model,
                'f2_model': self.f2_odds_model,
                'feature_cols': self.feature_cols
            }, f)
        logger.info("Odds imputer saved to {filepath}")
    
    @classmethod
    def load(cls, filepath: str):
        """Load the imputer models"""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
        
        imputer = cls()
        imputer.f1_odds_model = data['f1_model']
        imputer.f2_odds_model = data['f2_model']
        imputer.feature_cols = data['feature_cols']
        
        logger.info("Odds imputer loaded from {filepath}")
        return imputer


if __name__ == "__main__":
    # Test the odds imputer
    import src.data.config
    
    logger.info("="*80)
    logger.info("TRAINING ODDS IMPUTATION MODEL")
    logger.info("="*80)
    
    # Load data
    df = pd.read_csv(config.DATA_PATH)
    df['event_date'] = pd.to_datetime(df['event_date'])
    
    # Only train on pre-2025 data (to avoid leakage)
    train_mask = df['event_date'].dt.year < 2025
    train_data = df[train_mask].copy()
    
    logger.info("\nTraining data: {len(train_data)} fights")
    logger.info("Fights with odds: {train_data['f_1_odds'].notna().sum()} ({train_data['f_1_odds'].notna().sum()/len(train_data)*100:.1f}%)")
    
    # Train imputer
    imputer = OddsImputer()
    imputer.train(train_data)
    
    # Save model
    os.makedirs(config.RESULTS_DIR, exist_ok=True)
    imputer.save(f'{config.RESULTS_DIR}/odds_imputer.pkl')
    
    # Test on 2025 data
    test_mask = df['event_date'].dt.year >= 2025
    test_data = df[test_mask].copy()
    
    logger.info(f"\n" + "="*80)
    logger.info("TESTING ON 2025 DATA")
    logger.info("="*80)
    logger.info("2025 fights: {len(test_data)}")
    logger.info("Missing odds: {test_data['f_1_odds'].isna().sum()}")
    
    # Impute missing odds
    test_imputed = imputer.impute_missing_odds(test_data)
    
    logger.info("\nAfter imputation:")
    logger.info("Missing odds: {test_imputed['f_1_odds'].isna().sum()}")
    
    # Show some examples
    missing_before = test_data['f_1_odds'].isna()
    if missing_before.sum() > 0:
        logger.info("\nExample imputed odds:")
        examples = test_imputed[missing_before].head(5)
        for idx, row in examples.iterrows():
            logger.info(f"  {row['f_1_name']} vs {row['f_2_name']}: "
                  f"F1 odds={row['f_1_odds']:.2f}, F2 odds={row['f_2_odds']:.2f}")

