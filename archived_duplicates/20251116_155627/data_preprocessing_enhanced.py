"""
Enhanced Data Preprocessing with Advanced Feature Engineering
Adds more sophisticated features to improve accuracy
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Tuple, List
import warnings
warnings.filterwarnings('ignore')

# Import base preprocessor
from data_preprocessing import DataPreprocessor


class EnhancedDataPreprocessor(DataPreprocessor):
    """Enhanced preprocessor with advanced feature engineering"""
    
    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Enhanced feature engineering with more sophisticated features
        """
        # Start with base features
        features_df = super().engineer_features(df)
        
        print("Adding enhanced features...")
        
        # Ratio features (often more stable than differences)
        features_df['height_ratio'] = features_df['f_1_fighter_height_cm'] / (features_df['f_2_fighter_height_cm'] + 1)
        features_df['reach_ratio'] = features_df['f_1_fighter_reach_cm'] / (features_df['f_2_fighter_reach_cm'] + 1)
        features_df['weight_ratio'] = features_df['f_1_fighter_weight_lbs'] / (features_df['f_2_fighter_weight_lbs'] + 1)
        
        # Experience features
        features_df['experience_diff'] = features_df['f_1_total_fights'] - features_df['f_2_total_fights']
        features_df['experience_ratio'] = features_df['f_1_total_fights'] / (features_df['f_2_total_fights'] + 1)
        
        # Striking efficiency ratios
        f1_strike_eff = features_df['f_1_fighter_Str_Acc'].fillna(0) * features_df['f_1_fighter_SlpM'].fillna(0)
        f2_strike_eff = features_df['f_2_fighter_Str_Acc'].fillna(0) * features_df['f_2_fighter_SlpM'].fillna(0)
        features_df['strike_efficiency_diff'] = f1_strike_eff - f2_strike_eff
        
        # Grappling advantage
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
        
        # Physical advantage score
        features_df['physical_advantage'] = (
            (features_df['height_diff'] / 10) * 0.3 +
            (features_df['reach_diff'] / 10) * 0.4 +
            (features_df['weight_diff'] / 10) * 0.3
        )
        
        # Age advantage (younger often better in MMA)
        if 'age_diff' in features_df.columns:
            features_df['age_advantage'] = -features_df['age_diff']  # Negative because younger is better
        
        # Odds-based features (if available)
        if 'f_1_odds' in features_df.columns:
            # Implied probability from odds
            features_df['f_1_implied_prob'] = 1 / (features_df['f_1_odds'] + 1)
            features_df['f_2_implied_prob'] = 1 / (features_df['f_2_odds'] + 1)
            features_df['implied_prob_diff'] = features_df['f_1_implied_prob'] - features_df['f_2_implied_prob']
            
            # Value indicator (if model thinks differently than odds)
            features_df['odds_value'] = features_df['win_pct_diff'] - features_df['implied_prob_diff']
        
        # Ranking features (enhanced)
        if 'f_1_ranking' in features_df.columns:
            # Ranking advantage (lower number = better)
            f1_rank = features_df['f_1_ranking'].fillna(999)
            f2_rank = features_df['f_2_ranking'].fillna(999)
            features_df['ranking_advantage'] = f2_rank - f1_rank  # Positive = f1 better
            
            # Top 5/10 indicators
            features_df['f_1_top5'] = (f1_rank <= 5).astype(int)
            features_df['f_1_top10'] = (f1_rank <= 10).astype(int)
            features_df['f_2_top5'] = (f2_rank <= 5).astype(int)
            features_df['f_2_top10'] = (f2_rank <= 10).astype(int)
        
        # Interaction features
        features_df['reach_height_interaction'] = features_df['reach_diff'] * features_df['height_diff']
        features_df['experience_skill_interaction'] = features_df['experience_diff'] * features_df['skill_score_diff']
        
        # Weight class features (if available)
        if 'weight_class' in df.columns:
            # Encode weight classes (heavier classes might favor power)
            weight_class_map = {
                'Strawweight': 1, 'Flyweight': 2, 'Bantamweight': 3, 'Featherweight': 4,
                'Lightweight': 5, 'Welterweight': 6, 'Middleweight': 7, 'Light Heavyweight': 8,
                'Heavyweight': 9
            }
            features_df['weight_class_encoded'] = df['weight_class'].map(weight_class_map).fillna(5)
        
        print(f"Enhanced features added. Total features: {len([c for c in features_df.columns if c not in ['event_date']])}")
        
        return features_df





