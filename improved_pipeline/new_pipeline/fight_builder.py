"""
Stage 3: Build Fight Record with Validation
Creates fight record from extracted stats
"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
from typing import Dict, Optional
from fighter_stats_extractor import FighterStats

class FightBuilder:
    """
    Builds fight records from validated fighter stats
    """
    
    def __init__(self, raw_data_template: pd.DataFrame):
        """
        Args:
            raw_data_template: Template DataFrame with all columns
        """
        self.template = raw_data_template
        self.validation_log = []
    
    def build_fight(self, f1_stats: FighterStats, f2_stats: FighterStats,
                   event_date: str, event_name: str,
                   f1_odds: Optional[float] = None,
                   f2_odds: Optional[float] = None) -> pd.Series:
        """
        Build a fight record from validated stats
        
        Args:
            f1_stats: Validated stats for fighter 1
            f2_stats: Validated stats for fighter 2
            event_date: Event date (YYYY-MM-DD)
            event_name: Event name
            f1_odds: Optional odds for fighter 1
            f2_odds: Optional odds for fighter 2
            
        Returns:
            Validated fight record as Series
        """
        logger.info("\nBuilding fight: {f1_stats.name} vs {f2_stats.name}")
        
        # Create empty fight record
        fight = pd.Series(index=self.template.columns, dtype=object)
        
        # Set fighter names
        fight['f_1_name'] = f1_stats.name
        fight['f_2_name'] = f2_stats.name
        fight['event_date'] = pd.to_datetime(event_date)
        fight['event_name'] = event_name
        
        # Copy f1 stats to f_1_* columns
        fight['f_1_fighter_w'] = f1_stats.wins
        fight['f_1_fighter_l'] = f1_stats.losses
        fight['f_1_fighter_d'] = f1_stats.draws
        fight['f_1_fighter_TD_Avg'] = f1_stats.td_avg
        fight['f_1_fighter_SlpM'] = f1_stats.slpm
        fight['f_1_fighter_Str_Acc'] = f1_stats.str_acc
        if f1_stats.height_cm is not None:
            fight['f_1_fighter_height_cm'] = f1_stats.height_cm
        if f1_stats.reach_cm is not None:
            fight['f_1_fighter_reach_cm'] = f1_stats.reach_cm
        
        # Copy f2 stats to f_2_* columns
        fight['f_2_fighter_w'] = f2_stats.wins
        fight['f_2_fighter_l'] = f2_stats.losses
        fight['f_2_fighter_d'] = f2_stats.draws
        fight['f_2_fighter_TD_Avg'] = f2_stats.td_avg
        fight['f_2_fighter_SlpM'] = f2_stats.slpm
        fight['f_2_fighter_Str_Acc'] = f2_stats.str_acc
        if f2_stats.height_cm is not None:
            fight['f_2_fighter_height_cm'] = f2_stats.height_cm
        if f2_stats.reach_cm is not None:
            fight['f_2_fighter_reach_cm'] = f2_stats.reach_cm
        
        # Add odds if provided
        if f1_odds is not None:
            fight['f_1_odds'] = f1_odds
        if f2_odds is not None:
            fight['f_2_odds'] = f2_odds
        
        # Set winner to None (unknown)
        fight['winner'] = None
        
        # Fill missing columns with defaults to avoid errors in preprocessing
        # Copy defaults from template (use first row as template)
        template_row = self.template.iloc[0]
        for col in self.template.columns:
            if pd.isna(fight[col]) and col not in ['f_1_name', 'f_2_name', 'event_date', 'event_name', 'winner']:
                if pd.notna(template_row[col]):
                    fight[col] = template_row[col]
                elif self.template[col].dtype == 'float64':
                    fight[col] = 0.0
                elif self.template[col].dtype == 'int64':
                    fight[col] = 0
                else:
                    fight[col] = None
        
        # Validate the built fight
        self._validate_fight(fight, f1_stats, f2_stats)
        
        logger.info("  ✅ Fight record built and validated")
        self.validation_log.append(f"✅ Built fight: {f1_stats.name} vs {f2_stats.name}")
        
        return fight
    
    def _validate_fight(self, fight: pd.Series, f1_stats: FighterStats, f2_stats: FighterStats):
        """
        Validate that fight record matches input stats
        
        This is CRITICAL - ensures stats weren't swapped
        """
        # Verify f1 stats match
        if fight['f_1_fighter_w'] != f1_stats.wins:
            raise ValueError(
                f"FIGHT VALIDATION FAILED: f1 wins mismatch. "
                f"Expected {f1_stats.wins} ({f1_stats.name}), got {fight['f_1_fighter_w']}"
            )
        
        if abs(fight['f_1_fighter_TD_Avg'] - f1_stats.td_avg) > 0.01:
            raise ValueError(
                f"FIGHT VALIDATION FAILED: f1 TD_Avg mismatch. "
                f"Expected {f1_stats.td_avg:.2f} ({f1_stats.name}), got {fight['f_1_fighter_TD_Avg']:.2f}"
            )
        
        # Verify f2 stats match
        if fight['f_2_fighter_w'] != f2_stats.wins:
            raise ValueError(
                f"FIGHT VALIDATION FAILED: f2 wins mismatch. "
                f"Expected {f2_stats.wins} ({f2_stats.name}), got {fight['f_2_fighter_w']}"
            )
        
        if abs(fight['f_2_fighter_TD_Avg'] - f2_stats.td_avg) > 0.01:
            raise ValueError(
                f"FIGHT VALIDATION FAILED: f2 TD_Avg mismatch. "
                f"Expected {f2_stats.td_avg:.2f} ({f2_stats.name}), got {fight['f_2_fighter_TD_Avg']:.2f}"
            )
        
        # Verify names match
        if fight['f_1_name'] != f1_stats.name:
            raise ValueError(f"f1 name mismatch: expected {f1_stats.name}, got {fight['f_1_name']}")
        
        if fight['f_2_name'] != f2_stats.name:
            raise ValueError(f"f2 name mismatch: expected {f2_stats.name}, got {fight['f_2_name']}")
        
        # Verify stats aren't swapped (f1 shouldn't have f2's stats)
        if (fight['f_1_fighter_w'] == f2_stats.wins and 
            fight['f_1_fighter_TD_Avg'] == f2_stats.td_avg):
            raise ValueError(
                f"CRITICAL ERROR: f1 stats appear to be f2's stats! "
                f"f1 has {f2_stats.name}'s stats. This is the bug we're preventing."
            )
        
        if (fight['f_2_fighter_w'] == f1_stats.wins and 
            fight['f_2_fighter_TD_Avg'] == f1_stats.td_avg):
            raise ValueError(
                f"CRITICAL ERROR: f2 stats appear to be f1's stats! "
                f"f2 has {f1_stats.name}'s stats. This is the bug we're preventing."
            )
    
    def get_validation_log(self) -> list:
        """Get validation log"""
        return self.validation_log

