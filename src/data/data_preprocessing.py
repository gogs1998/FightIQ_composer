"""
Enhanced Data Preprocessing Module for UFC Fight Prediction Pipeline
Includes improved feature engineering with interaction features
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
from datetime import datetime
from typing import Tuple, List
import warnings
warnings.filterwarnings('ignore')


class DataPreprocessor:
    """Handles data loading, cleaning, and temporal splitting"""
    
    def __init__(self, data_path: str = '../UFC_full_data_silver.csv', use_odds_imputation: bool = True):
        self.data_path = data_path
        self.raw_data = None
        self.processed_data = None
        self.odds_imputer = None
        self.use_odds_imputation = use_odds_imputation
        
        # Load odds imputer if available
        if use_odds_imputation:
            try:
                import pickle
                import os
                import src.data.config
                imputer_path = f'{config.RESULTS_DIR}/odds_imputer.pkl'
                if os.path.exists(imputer_path):
                    from src.features.odds_imputation import OddsImputer
                    self.odds_imputer = OddsImputer.load(imputer_path)
                    logger.info("Loaded odds imputation model")
            except Exception as e:
                logger.info("Could not load odds imputer: {e}")
                self.odds_imputer = None
        
    def load_data(self) -> pd.DataFrame:
        """Load the raw UFC data"""
        logger.info("Loading data...")
        self.raw_data = pd.read_csv(self.data_path)
        logger.info("Loaded {len(self.raw_data)} fights")
        return self.raw_data
    
    def identify_leakage_features(self) -> List[str]:
        """
        Identify features that would cause data leakage.
        These are features that are only known AFTER the fight.
        """
        leakage_patterns = [
            # Fight outcome features
            'winner', 'result', 'result_details', 'finish_round', 'finish_time',
            
            # Round-by-round stats (from the actual fight)
            'f_1_r1_', 'f_1_r2_', 'f_1_r3_', 'f_1_r4_', 'f_1_r5_',
            'f_2_r1_', 'f_2_r2_', 'f_2_r3_', 'f_2_r4_', 'f_2_r5_',
            
            # Fight-specific stats (from the actual fight)
            'f_1_knockdowns', 'f_1_total_strikes_att', 'f_1_total_strikes_succ',
            'f_1_sig_strikes_att', 'f_1_sig_strikes_succ', 'f_1_takedown_att',
            'f_1_takedown_succ', 'f_1_submission_att', 'f_1_reversals', 'f_1_ctrl_time_sec',
            'f_2_knockdowns', 'f_2_total_strikes_att', 'f_2_total_strikes_succ',
            'f_2_sig_strikes_att', 'f_2_sig_strikes_succ', 'f_2_takedown_att',
            'f_2_takedown_succ', 'f_2_submission_att', 'f_2_reversals', 'f_2_ctrl_time_sec',
            
            # URLs (not useful for prediction)
            'fight_url', 'event_url', 'f_1_url', 'f_2_url', 'f_1_fighter_url', 'f_2_fighter_url',
        ]
        
        leakage_cols = []
        for col in self.raw_data.columns:
            for pattern in leakage_patterns:
                if pattern in col:
                    leakage_cols.append(col)
                    break
        
        return list(set(leakage_cols))
    
    def create_target(self, df: pd.DataFrame) -> pd.Series:
        """Create binary target: 1 if fighter 1 wins, 0 if fighter 2 wins"""
        target = (df['winner'] == df['f_1_name']).astype(int)
        return target
    
    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Engineer features from pre-fight data only.
        Includes enhanced features: ratios, interactions, and composite scores.
        """
        features_df = df.copy()
        
        # Convert event_date to datetime
        features_df['event_date'] = pd.to_datetime(features_df['event_date'])
        
        # Physical attributes differences
        features_df['height_diff'] = features_df['f_1_fighter_height_cm'] - features_df['f_2_fighter_height_cm']
        features_df['reach_diff'] = features_df['f_1_fighter_reach_cm'] - features_df['f_2_fighter_reach_cm']
        features_df['weight_diff'] = features_df['f_1_fighter_weight_lbs'] - features_df['f_2_fighter_weight_lbs']
        
        # Physical ratios (more stable than differences)
        features_df['height_ratio'] = features_df['f_1_fighter_height_cm'] / (features_df['f_2_fighter_height_cm'] + 1)
        features_df['reach_ratio'] = features_df['f_1_fighter_reach_cm'] / (features_df['f_2_fighter_reach_cm'] + 1)
        features_df['weight_ratio'] = features_df['f_1_fighter_weight_lbs'] / (features_df['f_2_fighter_weight_lbs'] + 1)
        
        # Age calculation (if DOB available)
        if 'f_1_fighter_dob' in features_df.columns:
            features_df['f_1_age'] = (features_df['event_date'] - pd.to_datetime(features_df['f_1_fighter_dob'], errors='coerce')).dt.days / 365.25
            features_df['f_2_age'] = (features_df['event_date'] - pd.to_datetime(features_df['f_2_fighter_dob'], errors='coerce')).dt.days / 365.25
            features_df['age_diff'] = features_df['f_1_age'] - features_df['f_2_age']
            features_df['age_advantage'] = -features_df['age_diff']  # Negative because younger is better
        
        # Career record features
        features_df['f_1_total_fights'] = (features_df['f_1_fighter_w'].fillna(0) + 
                                          features_df['f_1_fighter_l'].fillna(0) + 
                                          features_df['f_1_fighter_d'].fillna(0))
        features_df['f_2_total_fights'] = (features_df['f_2_fighter_w'].fillna(0) + 
                                          features_df['f_2_fighter_l'].fillna(0) + 
                                          features_df['f_2_fighter_d'].fillna(0))
        
        features_df['f_1_win_pct'] = features_df['f_1_fighter_w'] / (features_df['f_1_total_fights'] + 1)
        features_df['f_2_win_pct'] = features_df['f_2_fighter_w'] / (features_df['f_2_total_fights'] + 1)
        features_df['win_pct_diff'] = features_df['f_1_win_pct'] - features_df['f_2_win_pct']
        
        # Experience features
        features_df['experience_diff'] = features_df['f_1_total_fights'] - features_df['f_2_total_fights']
        features_df['experience_ratio'] = features_df['f_1_total_fights'] / (features_df['f_2_total_fights'] + 1)
        
        # Striking stats differences (career averages - known before fight)
        features_df['slpm_diff'] = features_df['f_1_fighter_SlpM'].fillna(0) - features_df['f_2_fighter_SlpM'].fillna(0)
        features_df['str_acc_diff'] = features_df['f_1_fighter_Str_Acc'].fillna(0) - features_df['f_2_fighter_Str_Acc'].fillna(0)
        features_df['sapm_diff'] = features_df['f_1_fighter_SApM'].fillna(0) - features_df['f_2_fighter_SApM'].fillna(0)
        features_df['str_def_diff'] = features_df['f_1_fighter_Str_Def'].fillna(0) - features_df['f_2_fighter_Str_Def'].fillna(0)
        
        # Striking efficiency (accuracy * strikes per minute)
        f1_strike_eff = features_df['f_1_fighter_Str_Acc'].fillna(0) * features_df['f_1_fighter_SlpM'].fillna(0)
        f2_strike_eff = features_df['f_2_fighter_Str_Acc'].fillna(0) * features_df['f_2_fighter_SlpM'].fillna(0)
        features_df['strike_efficiency_diff'] = f1_strike_eff - f2_strike_eff
        
        # Grappling stats differences
        features_df['td_avg_diff'] = features_df['f_1_fighter_TD_Avg'].fillna(0) - features_df['f_2_fighter_TD_Avg'].fillna(0)
        features_df['td_acc_diff'] = features_df['f_1_fighter_TD_Acc'].fillna(0) - features_df['f_2_fighter_TD_Acc'].fillna(0)
        features_df['td_def_diff'] = features_df['f_1_fighter_TD_Def'].fillna(0) - features_df['f_2_fighter_TD_Def'].fillna(0)
        features_df['sub_avg_diff'] = features_df['f_1_fighter_Sub_Avg'].fillna(0) - features_df['f_2_fighter_Sub_Avg'].fillna(0)
        
        # Grappling advantage composite
        f1_grapple = (features_df['f_1_fighter_TD_Avg'].fillna(0) * features_df['f_1_fighter_TD_Acc'].fillna(0) + 
                     features_df['f_1_fighter_Sub_Avg'].fillna(0))
        f2_grapple = (features_df['f_2_fighter_TD_Avg'].fillna(0) * features_df['f_2_fighter_TD_Acc'].fillna(0) + 
                     features_df['f_2_fighter_Sub_Avg'].fillna(0))
        features_df['grappling_advantage'] = f1_grapple - f2_grapple
        
        # Defense advantage
        features_df['defense_advantage'] = (features_df['f_1_fighter_Str_Def'].fillna(0) + 
                                            features_df['f_1_fighter_TD_Def'].fillna(0)) - \
                                           (features_df['f_2_fighter_Str_Def'].fillna(0) + 
                                            features_df['f_2_fighter_TD_Def'].fillna(0))
        
        # Combined skill score
        f1_skill = (features_df['f_1_win_pct'] * 0.3 + 
                   features_df['f_1_fighter_Str_Acc'].fillna(0) * 0.2 +
                   features_df['f_1_fighter_Str_Def'].fillna(0) * 0.2 +
                   features_df['f_1_fighter_TD_Acc'].fillna(0) * 0.15 +
                   features_df['f_1_fighter_TD_Def'].fillna(0) * 0.15)
        f2_skill = (features_df['f_2_win_pct'] * 0.3 + 
                   features_df['f_2_fighter_Str_Acc'].fillna(0) * 0.2 +
                   features_df['f_2_fighter_Str_Def'].fillna(0) * 0.2 +
                   features_df['f_2_fighter_TD_Acc'].fillna(0) * 0.15 +
                   features_df['f_2_fighter_TD_Def'].fillna(0) * 0.15)
        features_df['skill_score_diff'] = f1_skill - f2_skill
        
        # Physical advantage composite
        features_df['physical_advantage'] = (
            (features_df['height_diff'] / 10) * 0.3 +
            (features_df['reach_diff'] / 10) * 0.4 +
            (features_df['weight_diff'] / 10) * 0.3
        )
        
        # Ranking features
        if 'f_1_ranking' in features_df.columns:
            features_df['f_1_ranked'] = features_df['f_1_ranking'].notna().astype(int)
            features_df['f_2_ranked'] = features_df['f_2_ranking'].notna().astype(int)
            features_df['ranked_diff'] = features_df['f_1_ranked'] - features_df['f_2_ranked']
            # Lower ranking number = better (rank 1 is best)
            f1_rank = features_df['f_1_ranking'].fillna(999)
            f2_rank = features_df['f_2_ranking'].fillna(999)
            features_df['ranking_diff'] = f2_rank - f1_rank
            features_df['ranking_advantage'] = f2_rank - f1_rank
            
            # Top 5/10 indicators
            features_df['f_1_top5'] = (f1_rank <= 5).astype(int)
            features_df['f_1_top10'] = (f1_rank <= 10).astype(int)
            features_df['f_2_top5'] = (f2_rank <= 5).astype(int)
            features_df['f_2_top10'] = (f2_rank <= 10).astype(int)
        
        # Betting odds features (if available)
        if 'f_1_odds' in features_df.columns:
            features_df['f_1_odds'] = pd.to_numeric(features_df['f_1_odds'], errors='coerce')
            features_df['f_2_odds'] = pd.to_numeric(features_df['f_2_odds'], errors='coerce')
            
            # Impute missing odds if imputer available
            if hasattr(self, 'odds_imputer') and self.odds_imputer is not None:
                missing_mask = features_df['f_1_odds'].isna() | features_df['f_2_odds'].isna()
                if missing_mask.sum() > 0:
                    # Use raw data for imputation
                    f1_pred, f2_pred = self.odds_imputer.predict(self.raw_data.loc[features_df.index])
                    features_df.loc[missing_mask, 'f_1_odds'] = f1_pred[missing_mask]
                    features_df.loc[missing_mask, 'f_2_odds'] = f2_pred[missing_mask]
            
            features_df['odds_diff'] = features_df['f_1_odds'] - features_df['f_2_odds']
            features_df['f_1_favorite'] = (features_df['f_1_odds'] < features_df['f_2_odds']).astype(int)
            
            # Implied probability from odds
            features_df['f_1_implied_prob'] = 1 / (features_df['f_1_odds'] + 1)
            features_df['f_2_implied_prob'] = 1 / (features_df['f_2_odds'] + 1)
            features_df['implied_prob_diff'] = features_df['f_1_implied_prob'] - features_df['f_2_implied_prob']
        
        # Fight context features
        features_df['title_fight'] = features_df['title_fight'].astype(int) if 'title_fight' in features_df.columns else 0
        features_df['num_rounds'] = features_df['num_rounds'].fillna(3)
        
        # Stance encoding
        if 'f_1_fighter_stance' in features_df.columns:
            features_df['f_1_stance_orthodox'] = (features_df['f_1_fighter_stance'] == 'Orthodox').astype(int)
            features_df['f_1_stance_southpaw'] = (features_df['f_1_fighter_stance'] == 'Southpaw').astype(int)
            features_df['f_2_stance_orthodox'] = (features_df['f_2_fighter_stance'] == 'Orthodox').astype(int)
            features_df['f_2_stance_southpaw'] = (features_df['f_2_fighter_stance'] == 'Southpaw').astype(int)
            features_df['stance_match'] = (features_df['f_1_fighter_stance'] == features_df['f_2_fighter_stance']).astype(int)
        
        # Feature interactions (multiply important features)
        # Common interactions that are likely to be useful
        if 'win_pct_diff' in features_df.columns and 'odds_diff' in features_df.columns:
            features_df['win_pct_x_odds'] = features_df['win_pct_diff'] * features_df['odds_diff']
        
        if 'slpm_diff' in features_df.columns and 'str_acc_diff' in features_df.columns:
            features_df['striking_x_accuracy'] = features_df['slpm_diff'] * features_df['str_acc_diff']
        
        if 'f_1_total_fights' in features_df.columns and 'f_1_age' in features_df.columns:
            features_df['experience_x_age_f1'] = features_df['f_1_total_fights'] * features_df['f_1_age']
        
        if 'f_2_total_fights' in features_df.columns and 'f_2_age' in features_df.columns:
            features_df['experience_x_age_f2'] = features_df['f_2_total_fights'] * features_df['f_2_age']
        
        if 'reach_diff' in features_df.columns and 'height_diff' in features_df.columns:
            features_df['reach_x_height'] = features_df['reach_diff'] * features_df['height_diff']
        
        if 'skill_score_diff' in features_df.columns and 'physical_advantage' in features_df.columns:
            features_df['skill_x_physical'] = features_df['skill_score_diff'] * features_df['physical_advantage']
        
        # Polynomial features for top important features (squared and cubed)
        # These capture non-linear relationships
        top_features_for_poly = ['win_pct_diff', 'odds_diff', 'slpm_diff', 'implied_prob_diff']
        for feat in top_features_for_poly:
            if feat in features_df.columns:
                features_df[f'{feat}_squared'] = features_df[feat] ** 2
                features_df[f'{feat}_cubed'] = features_df[feat] ** 3
        
        return features_df
    
    def prepare_features(self) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Main method to prepare features and target.
        Returns features DataFrame and target Series.
        """
        if self.raw_data is None:
            self.load_data()
        
        logger.info("Identifying leakage features...")
        leakage_cols = self.identify_leakage_features()
        logger.info("Removing {len(leakage_cols)} leakage features")
        
        # Remove leakage features
        safe_data = self.raw_data.drop(columns=leakage_cols, errors='ignore')
        
        logger.info("Engineering features...")
        features_df = self.engineer_features(safe_data)
        
        # Create target
        target = self.create_target(self.raw_data)
        
        # Select only engineered and original safe features
        exclude_cols = ['event_date', 'f_1_name', 'f_2_name', 'winner', 
                       'event_name', 'referee', 'event_city', 'event_state', 
                       'event_country', 'f_1_fighter_f_name', 'f_1_fighter_l_name',
                       'f_1_fighter_nickname', 'f_2_fighter_f_name', 'f_2_fighter_l_name',
                       'f_2_fighter_nickname', 'weight_class', 'gender',
                       'f_1_fighter_stance', 'f_2_fighter_stance', 'f_1_fighter_dob', 'f_2_fighter_dob']
        
        # Get numeric columns only
        numeric_cols = features_df.select_dtypes(include=[np.number]).columns.tolist()
        feature_cols = [col for col in numeric_cols if col not in exclude_cols]
        
        # Keep event_date for temporal splitting
        features_df = features_df[feature_cols + ['event_date']]
        
        self.processed_data = features_df
        self.target = target
        
        logger.info("Final feature count: {len(feature_cols)}")
        logger.info("Features shape: {features_df.shape}")
        
        return features_df, target
    
    def temporal_split(self, features_df: pd.DataFrame, target: pd.Series, 
                       holdout_year: int = 2025) -> Tuple[pd.DataFrame, pd.Series, 
                                                          pd.DataFrame, pd.Series,
                                                          pd.DataFrame, pd.Series]:
        """
        Split data temporally:
        - Train: All data before holdout_year
        - Validation: Last 20% of pre-holdout data (for validation during training)
        - Test: All data from holdout_year (final evaluation)
        """
        logger.info("\nPerforming temporal split with {holdout_year} as holdout...")
        
        # Convert event_date to datetime if not already
        features_df['event_date'] = pd.to_datetime(features_df['event_date'])
        
        # Test set: holdout year
        test_mask = features_df['event_date'].dt.year >= holdout_year
        X_test = features_df[test_mask].drop(columns=['event_date'])
        y_test = target[test_mask]
        
        # Training data: before holdout year
        train_val_mask = features_df['event_date'].dt.year < holdout_year
        X_train_val = features_df[train_val_mask].drop(columns=['event_date'])
        y_train_val = target[train_val_mask]
        
        # Sort by date for proper temporal validation split
        train_val_dates = features_df[train_val_mask]['event_date']
        sorted_idx = train_val_dates.sort_values().index
        
        X_train_val = X_train_val.loc[sorted_idx]
        y_train_val = y_train_val.loc[sorted_idx]
        
        # Validation set: last 20% of pre-holdout data
        val_size = int(len(X_train_val) * 0.2)
        X_val = X_train_val.iloc[-val_size:]
        y_val = y_train_val.iloc[-val_size:]
        
        # Train set: remaining pre-holdout data
        X_train = X_train_val.iloc[:-val_size]
        y_train = y_train_val.iloc[:-val_size]
        
        logger.info("Train set: {len(X_train)} fights")
        logger.info("Validation set: {len(X_val)} fights")
        logger.info("Test set: {len(X_test)} fights (holdout year {holdout_year})")
        
        return X_train, y_train, X_val, y_val, X_test, y_test
    
    def handle_missing_values(self, X_train: pd.DataFrame, X_val: pd.DataFrame, 
                             X_test: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Handle missing values in features"""
        logger.info("\nHandling missing values...")
        
        # Fill numeric columns with median
        numeric_cols = X_train.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            median_val = X_train[col].median()
            X_train[col] = X_train[col].fillna(median_val)
            X_val[col] = X_val[col].fillna(median_val)
            X_test[col] = X_test[col].fillna(median_val)
        
        # Fill remaining with 0
        X_train = X_train.fillna(0)
        X_val = X_val.fillna(0)
        X_test = X_test.fillna(0)
        
        logger.info("Missing values handled")
        return X_train, X_val, X_test

