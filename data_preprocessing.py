"""
Data Preprocessing Module for UFC Fight Prediction Pipeline
Handles data loading, cleaning, and temporal splitting with no data leakage
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Tuple, List
import warnings
warnings.filterwarnings('ignore')


class DataPreprocessor:
    """Handles data loading, cleaning, and temporal splitting"""
    
    def __init__(self, data_path: str = 'UFC_full_data_silver.csv'):
        self.data_path = data_path
        self.raw_data = None
        self.processed_data = None
        
    def load_data(self) -> pd.DataFrame:
        """Load the raw UFC data"""
        print("Loading data...")
        self.raw_data = pd.read_csv(self.data_path)
        print(f"Loaded {len(self.raw_data)} fights")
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
        # Create target based on winner column
        target = (df['winner'] == df['f_1_name']).astype(int)
        return target
    
    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Engineer features from pre-fight data only.
        All features must be known BEFORE the fight starts.
        """
        features_df = df.copy()
        
        # Convert event_date to datetime
        features_df['event_date'] = pd.to_datetime(features_df['event_date'])
        
        # Physical attributes differences
        features_df['height_diff'] = features_df['f_1_fighter_height_cm'] - features_df['f_2_fighter_height_cm']
        features_df['reach_diff'] = features_df['f_1_fighter_reach_cm'] - features_df['f_2_fighter_reach_cm']
        features_df['weight_diff'] = features_df['f_1_fighter_weight_lbs'] - features_df['f_2_fighter_weight_lbs']
        
        # Age calculation (if DOB available)
        if 'f_1_fighter_dob' in features_df.columns:
            features_df['f_1_age'] = (features_df['event_date'] - pd.to_datetime(features_df['f_1_fighter_dob'], errors='coerce')).dt.days / 365.25
            features_df['f_2_age'] = (features_df['event_date'] - pd.to_datetime(features_df['f_2_fighter_dob'], errors='coerce')).dt.days / 365.25
            features_df['age_diff'] = features_df['f_1_age'] - features_df['f_2_age']
        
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
        
        # Striking stats differences (career averages - known before fight)
        features_df['slpm_diff'] = features_df['f_1_fighter_SlpM'].fillna(0) - features_df['f_2_fighter_SlpM'].fillna(0)
        features_df['str_acc_diff'] = features_df['f_1_fighter_Str_Acc'].fillna(0) - features_df['f_2_fighter_Str_Acc'].fillna(0)
        features_df['sapm_diff'] = features_df['f_1_fighter_SApM'].fillna(0) - features_df['f_2_fighter_SApM'].fillna(0)
        features_df['str_def_diff'] = features_df['f_1_fighter_Str_Def'].fillna(0) - features_df['f_2_fighter_Str_Def'].fillna(0)
        
        # Grappling stats differences
        features_df['td_avg_diff'] = features_df['f_1_fighter_TD_Avg'].fillna(0) - features_df['f_2_fighter_TD_Avg'].fillna(0)
        features_df['td_acc_diff'] = features_df['f_1_fighter_TD_Acc'].fillna(0) - features_df['f_2_fighter_TD_Acc'].fillna(0)
        features_df['td_def_diff'] = features_df['f_1_fighter_TD_Def'].fillna(0) - features_df['f_2_fighter_TD_Def'].fillna(0)
        features_df['sub_avg_diff'] = features_df['f_1_fighter_Sub_Avg'].fillna(0) - features_df['f_2_fighter_Sub_Avg'].fillna(0)
        
        # Ranking features
        if 'f_1_ranking' in features_df.columns:
            features_df['f_1_ranked'] = features_df['f_1_ranking'].notna().astype(int)
            features_df['f_2_ranked'] = features_df['f_2_ranking'].notna().astype(int)
            features_df['ranked_diff'] = features_df['f_1_ranked'] - features_df['f_2_ranked']
            # Lower ranking number = better (rank 1 is best)
            features_df['ranking_diff'] = features_df['f_2_ranking'].fillna(999) - features_df['f_1_ranking'].fillna(999)
        
        # Betting odds features (if available)
        if 'f_1_odds' in features_df.columns:
            features_df['f_1_odds'] = pd.to_numeric(features_df['f_1_odds'], errors='coerce')
            features_df['f_2_odds'] = pd.to_numeric(features_df['f_2_odds'], errors='coerce')
            features_df['odds_diff'] = features_df['f_1_odds'] - features_df['f_2_odds']
            features_df['f_1_favorite'] = (features_df['f_1_odds'] < features_df['f_2_odds']).astype(int)
        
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
        
        return features_df
    
    def prepare_features(self) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Main method to prepare features and target.
        Returns features DataFrame and target Series.
        """
        if self.raw_data is None:
            self.load_data()
        
        print("Identifying leakage features...")
        leakage_cols = self.identify_leakage_features()
        print(f"Removing {len(leakage_cols)} leakage features")
        
        # Remove leakage features
        safe_data = self.raw_data.drop(columns=leakage_cols, errors='ignore')
        
        print("Engineering features...")
        features_df = self.engineer_features(safe_data)
        
        # Create target
        target = self.create_target(self.raw_data)
        
        # Select only engineered and original safe features
        # Exclude all non-numeric columns except event_date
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
        
        print(f"Final feature count: {len(feature_cols)}")
        print(f"Features shape: {features_df.shape}")
        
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
        print(f"\nPerforming temporal split with {holdout_year} as holdout...")
        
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
        
        print(f"Train set: {len(X_train)} fights ({X_train.index.min()} to {X_train.index.max()})")
        print(f"Validation set: {len(X_val)} fights")
        print(f"Test set: {len(X_test)} fights (holdout year {holdout_year})")
        
        return X_train, y_train, X_val, y_val, X_test, y_test
    
    def handle_missing_values(self, X_train: pd.DataFrame, X_val: pd.DataFrame, 
                             X_test: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Handle missing values in features"""
        print("\nHandling missing values...")
        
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
        
        print("Missing values handled")
        return X_train, X_val, X_test

