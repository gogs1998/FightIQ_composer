"""
Stage 2: Fighter Stat Extraction with Validation
Extracts fighter stats and verifies correctness
"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
from typing import Dict, Optional, Tuple
from dataclasses import dataclass

@dataclass
class FighterStats:
    """Container for validated fighter stats"""
    name: str
    wins: int
    losses: int
    draws: int
    total_fights: int
    win_pct: float
    td_avg: float
    slpm: float
    str_acc: float
    height_cm: Optional[float] = None
    reach_cm: Optional[float] = None
    age: Optional[float] = None
    
    def __post_init__(self):
        """Validate stats after initialization"""
        if self.total_fights != (self.wins + self.losses + self.draws):
            raise ValueError(f"Total fights mismatch: {self.total_fights} != {self.wins + self.losses + self.draws}")
        
        expected_win_pct = self.wins / (self.total_fights + 1)
        if abs(self.win_pct - expected_win_pct) > 0.001:
            raise ValueError(f"Win pct mismatch: {self.win_pct:.3f} != {expected_win_pct:.3f}")

class FighterStatsExtractor:
    """
    Extracts fighter stats with comprehensive validation
    """
    
    def __init__(self, raw_data: pd.DataFrame):
        self.raw_data = raw_data.copy()
        self.validation_log = []
    
    def extract_fighter_stats(self, fighter_name: str) -> FighterStats:
        """
        Extract stats for a fighter with validation
        
        Args:
            fighter_name: Name of fighter (must match dataset exactly)
            
        Returns:
            Validated FighterStats object
            
        Raises:
            ValueError: If fighter not found or stats invalid
        """
        logger.info("\nExtracting stats for: {fighter_name}")
        
        # Find all fights for this fighter
        fighter_fights = self.raw_data[
            (self.raw_data['f_1_name'] == fighter_name) |
            (self.raw_data['f_2_name'] == fighter_name)
        ]
        
        if len(fighter_fights) == 0:
            raise ValueError(f"Fighter '{fighter_name}' not found in dataset")
        
        # Get most recent fight
        latest_fight = fighter_fights.sort_values('event_date').iloc[-1]
        was_f1 = latest_fight['f_1_name'] == fighter_name
        
        # Extract stats - CRITICAL: Check which position fighter was in
        if was_f1:
            stats = self._extract_from_f1(latest_fight, fighter_name)
        else:
            stats = self._extract_from_f2(latest_fight, fighter_name)
        
        # Validate extracted stats
        self._validate_stats(stats, fighter_name, latest_fight, was_f1)
        
        logger.info("  ✅ Stats extracted: {stats.total_fights} fights, {stats.td_avg:.2f} TD/15min")
        self.validation_log.append(f"✅ {fighter_name}: {stats.total_fights} fights, {stats.td_avg:.2f} TD")
        
        return stats
    
    def _extract_from_f1(self, fight: pd.Series, fighter_name: str) -> FighterStats:
        """Extract stats when fighter was f_1"""
        return FighterStats(
            name=fighter_name,
            wins=int(fight['f_1_fighter_w']),
            losses=int(fight['f_1_fighter_l']),
            draws=int(fight['f_1_fighter_d']),
            total_fights=int(fight['f_1_fighter_w'] + fight['f_1_fighter_l'] + fight['f_1_fighter_d']),
            win_pct=float(fight['f_1_fighter_w'] / (fight['f_1_fighter_w'] + fight['f_1_fighter_l'] + fight['f_1_fighter_d'] + 1)),
            td_avg=float(fight['f_1_fighter_TD_Avg']) if pd.notna(fight['f_1_fighter_TD_Avg']) else 0.0,
            slpm=float(fight['f_1_fighter_SlpM']) if pd.notna(fight['f_1_fighter_SlpM']) else 0.0,
            str_acc=float(fight['f_1_fighter_Str_Acc']) if pd.notna(fight['f_1_fighter_Str_Acc']) else 0.0,
            height_cm=float(fight['f_1_fighter_height_cm']) if pd.notna(fight.get('f_1_fighter_height_cm')) else None,
            reach_cm=float(fight['f_1_fighter_reach_cm']) if pd.notna(fight.get('f_1_fighter_reach_cm')) else None,
        )
    
    def _extract_from_f2(self, fight: pd.Series, fighter_name: str) -> FighterStats:
        """Extract stats when fighter was f_2"""
        return FighterStats(
            name=fighter_name,
            wins=int(fight['f_2_fighter_w']),
            losses=int(fight['f_2_fighter_l']),
            draws=int(fight['f_2_fighter_d']),
            total_fights=int(fight['f_2_fighter_w'] + fight['f_2_fighter_l'] + fight['f_2_fighter_d']),
            win_pct=float(fight['f_2_fighter_w'] / (fight['f_2_fighter_w'] + fight['f_2_fighter_l'] + fight['f_2_fighter_d'] + 1)),
            td_avg=float(fight['f_2_fighter_TD_Avg']) if pd.notna(fight['f_2_fighter_TD_Avg']) else 0.0,
            slpm=float(fight['f_2_fighter_SlpM']) if pd.notna(fight['f_2_fighter_SlpM']) else 0.0,
            str_acc=float(fight['f_2_fighter_Str_Acc']) if pd.notna(fight['f_2_fighter_Str_Acc']) else 0.0,
            height_cm=float(fight['f_2_fighter_height_cm']) if pd.notna(fight.get('f_2_fighter_height_cm')) else None,
            reach_cm=float(fight['f_2_fighter_reach_cm']) if pd.notna(fight.get('f_2_fighter_reach_cm')) else None,
        )
    
    def _validate_stats(self, stats: FighterStats, fighter_name: str, 
                       source_fight: pd.Series, was_f1: bool):
        """
        Validate extracted stats match source data
        
        This is the CRITICAL validation that prevents the bug
        """
        # Cross-check with source fight
        if was_f1:
            source_wins = int(source_fight['f_1_fighter_w'])
            source_td = float(source_fight['f_1_fighter_TD_Avg']) if pd.notna(source_fight['f_1_fighter_TD_Avg']) else 0.0
        else:
            source_wins = int(source_fight['f_2_fighter_w'])
            source_td = float(source_fight['f_2_fighter_TD_Avg']) if pd.notna(source_fight['f_2_fighter_TD_Avg']) else 0.0
        
        # Verify we got the right fighter's stats
        if stats.wins != source_wins:
            raise ValueError(
                f"STAT VALIDATION FAILED: {fighter_name} wins mismatch. "
                f"Expected {source_wins} (from {'f_1' if was_f1 else 'f_2'}), got {stats.wins}"
            )
        
        if abs(stats.td_avg - source_td) > 0.01:
            raise ValueError(
                f"STAT VALIDATION FAILED: {fighter_name} TD_Avg mismatch. "
                f"Expected {source_td:.2f} (from {'f_1' if was_f1 else 'f_2'}), got {stats.td_avg:.2f}"
            )
        
        # Verify name matches
        if stats.name != fighter_name:
            raise ValueError(f"Name mismatch: expected {fighter_name}, got {stats.name}")
        
        # Additional sanity checks
        if stats.total_fights < 0:
            raise ValueError(f"Invalid total fights: {stats.total_fights}")
        
        if stats.win_pct < 0 or stats.win_pct > 1:
            raise ValueError(f"Invalid win pct: {stats.win_pct}")
        
        if stats.td_avg < 0:
            raise ValueError(f"Invalid TD_Avg: {stats.td_avg}")
    
    def extract_fight_stats(self, f1_name: str, f2_name: str) -> Tuple[FighterStats, FighterStats]:
        """
        Extract stats for both fighters in a fight
        
        Returns:
            Tuple of (f1_stats, f2_stats)
        """
        f1_stats = self.extract_fighter_stats(f1_name)
        f2_stats = self.extract_fighter_stats(f2_name)
        
        # Cross-validate: fighters shouldn't have identical stats
        if (f1_stats.wins == f2_stats.wins and 
            f1_stats.losses == f2_stats.losses and
            f1_stats.total_fights == f2_stats.total_fights):
            logger.info("  ⚠️  Warning: Fighters have identical records - possible data issue")
        
        return f1_stats, f2_stats
    
    def get_validation_log(self) -> list:
        """Get validation log"""
        return self.validation_log



