"""
Ultimate Data Preprocessing with Recent Form Tracking and Advanced Features
Tracks fighter history to compute recent form features
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Tuple, List, Dict
import warnings
warnings.filterwarnings('ignore')

from data_preprocessing_enhanced import EnhancedDataPreprocessor


class UltimateDataPreprocessor(EnhancedDataPreprocessor):
    """Ultimate preprocessor with recent form tracking and advanced features"""
    
    def __init__(self, data_path: str = 'UFC_full_data_silver.csv'):
        super().__init__(data_path)
        self.fighter_history = {}  # Track fighter performance over time
        
    def build_fighter_history(self, df: pd.DataFrame):
        """Build historical records for each fighter"""
        print("Building fighter history for recent form features...")
        
        # Sort by date
        df_sorted = df.sort_values('event_date')
        
        for idx, row in df_sorted.iterrows():
            f1_name = row['f_1_name']
            f2_name = row['f_2_name']
            winner = row['winner']
            event_date = pd.to_datetime(row['event_date'])
            
            # Initialize fighter records if needed
            if f1_name not in self.fighter_history:
                self.fighter_history[f1_name] = {
                    'fights': [],
                    'wins': 0,
                    'losses': 0,
                    'recent_results': []
                }
            if f2_name not in self.fighter_history:
                self.fighter_history[f2_name] = {
                    'fights': [],
                    'wins': 0,
                    'losses': 0,
                    'recent_results': []
                }
            
            # Record fight outcome (before updating records)
            f1_won = (winner == f1_name)
            
            # Store fight info
            self.fighter_history[f1_name]['fights'].append({
                'date': event_date,
                'opponent': f2_name,
                'won': f1_won,
                'index': idx
            })
            self.fighter_history[f2_name]['fights'].append({
                'date': event_date,
                'opponent': f1_name,
                'won': not f1_won,
                'index': idx
            })
            
            # Update records
            if f1_won:
                self.fighter_history[f1_name]['wins'] += 1
                self.fighter_history[f2_name]['losses'] += 1
            else:
                self.fighter_history[f1_name]['losses'] += 1
                self.fighter_history[f2_name]['wins'] += 1
            
            # Track recent results (last 5 fights)
            self.fighter_history[f1_name]['recent_results'].append(1 if f1_won else 0)
            self.fighter_history[f2_name]['recent_results'].append(1 if not f1_won else 0)
            
            # Keep only last 10 results
            if len(self.fighter_history[f1_name]['recent_results']) > 10:
                self.fighter_history[f1_name]['recent_results'] = self.fighter_history[f1_name]['recent_results'][-10:]
            if len(self.fighter_history[f2_name]['recent_results']) > 10:
                self.fighter_history[f2_name]['recent_results'] = self.fighter_history[f2_name]['recent_results'][-10:]
    
    def get_recent_form_features(self, fighter_name: str, fight_date: pd.Timestamp, fight_idx: int) -> Dict:
        """Get recent form features for a fighter up to a specific fight"""
        if fighter_name not in self.fighter_history:
            return {
                'recent_win_pct': 0.5,
                'recent_3_fights': 0.5,
                'recent_5_fights': 0.5,
                'win_streak': 0,
                'loss_streak': 0,
                'days_since_last_fight': 365,
                'total_fights_before': 0
            }
        
        # Get fights before this one
        past_fights = [f for f in self.fighter_history[fighter_name]['fights'] 
                      if f['date'] < fight_date]
        
        if not past_fights:
            return {
                'recent_win_pct': 0.5,
                'recent_3_fights': 0.5,
                'recent_5_fights': 0.5,
                'win_streak': 0,
                'loss_streak': 0,
                'days_since_last_fight': 365,
                'total_fights_before': 0
            }
        
        # Sort by date
        past_fights = sorted(past_fights, key=lambda x: x['date'], reverse=True)
        
        # Recent win percentage (last 5 fights)
        recent_5 = [f['won'] for f in past_fights[:5]]
        recent_5_pct = np.mean(recent_5) if recent_5 else 0.5
        
        # Recent 3 fights
        recent_3 = [f['won'] for f in past_fights[:3]]
        recent_3_pct = np.mean(recent_3) if recent_3 else 0.5
        
        # Overall recent win pct (last 10)
        recent_10 = [f['won'] for f in past_fights[:10]]
        recent_win_pct = np.mean(recent_10) if recent_10 else 0.5
        
        # Win/loss streak
        win_streak = 0
        loss_streak = 0
        for f in past_fights:
            if f['won']:
                if loss_streak > 0:
                    break
                win_streak += 1
            else:
                if win_streak > 0:
                    break
                loss_streak += 1
        
        # Days since last fight
        days_since = (fight_date - past_fights[0]['date']).days if past_fights else 365
        
        return {
            'recent_win_pct': recent_win_pct,
            'recent_3_fights': recent_3_pct,
            'recent_5_fights': recent_5_pct,
            'win_streak': win_streak,
            'loss_streak': loss_streak,
            'days_since_last_fight': days_since,
            'total_fights_before': len(past_fights)
        }
    
    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Ultimate feature engineering with recent form tracking
        """
        # Build fighter history from raw data (before removing leakage)
        if self.raw_data is not None:
            self.build_fighter_history(self.raw_data)
        else:
            # If raw_data not available, use df but need to ensure winner column exists
            if 'winner' in df.columns:
                self.build_fighter_history(df)
            else:
                print("Warning: 'winner' column not found, skipping recent form features")
                return super().engineer_features(df)
        
        # Start with enhanced features
        features_df = super().engineer_features(df)
        
        print("Adding recent form features...")
        
        # Add recent form features for each fighter
        f1_recent_features = []
        f2_recent_features = []
        
        for idx, row in features_df.iterrows():
            fight_date = pd.to_datetime(row['event_date'])
            # Get fighter names from original data
            if idx in self.raw_data.index:
                f1_name = self.raw_data.loc[idx, 'f_1_name']
                f2_name = self.raw_data.loc[idx, 'f_2_name']
            else:
                # Fallback to df if index doesn't match
                f1_name = df.loc[idx, 'f_1_name'] if idx in df.index else None
                f2_name = df.loc[idx, 'f_2_name'] if idx in df.index else None
                if f1_name is None or f2_name is None:
                    continue
            
            f1_form = self.get_recent_form_features(f1_name, fight_date, idx)
            f2_form = self.get_recent_form_features(f2_name, fight_date, idx)
            
            f1_recent_features.append(f1_form)
            f2_recent_features.append(f2_form)
        
        # Convert to DataFrame
        f1_df = pd.DataFrame(f1_recent_features, index=features_df.index)
        f2_df = pd.DataFrame(f2_recent_features, index=features_df.index)
        
        # Add fighter 1 recent form features
        for col in f1_df.columns:
            features_df[f'f_1_{col}'] = f1_df[col]
        
        # Add fighter 2 recent form features
        for col in f2_df.columns:
            features_df[f'f_2_{col}'] = f2_df[col]
        
        # Recent form differences
        features_df['recent_win_pct_diff'] = features_df['f_1_recent_win_pct'] - features_df['f_2_recent_win_pct']
        features_df['recent_3_diff'] = features_df['f_1_recent_3_fights'] - features_df['f_2_recent_3_fights']
        features_df['recent_5_diff'] = features_df['f_1_recent_5_fights'] - features_df['f_2_recent_5_fights']
        features_df['win_streak_diff'] = features_df['f_1_win_streak'] - features_df['f_2_win_streak']
        features_df['loss_streak_diff'] = features_df['f_1_loss_streak'] - features_df['f_2_loss_streak']
        features_df['days_since_diff'] = features_df['f_1_days_since_last_fight'] - features_df['f_2_days_since_last_fight']
        features_df['experience_diff_recent'] = features_df['f_1_total_fights_before'] - features_df['f_2_total_fights_before']
        
        # Momentum features
        features_df['f_1_momentum'] = features_df['f_1_win_streak'] - features_df['f_1_loss_streak']
        features_df['f_2_momentum'] = features_df['f_2_win_streak'] - features_df['f_2_loss_streak']
        features_df['momentum_diff'] = features_df['f_1_momentum'] - features_df['f_2_momentum']
        
        # Activity features (fighters who fight more often may be sharper)
        features_df['f_1_active'] = (features_df['f_1_days_since_last_fight'] < 180).astype(int)
        features_df['f_2_active'] = (features_df['f_2_days_since_last_fight'] < 180).astype(int)
        features_df['activity_advantage'] = features_df['f_1_active'] - features_df['f_2_active']
        
        print(f"Ultimate features added. Total features: {len([c for c in features_df.columns if c not in ['event_date']])}")
        
        return features_df

