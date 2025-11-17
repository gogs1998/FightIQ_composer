"""
Check if odds columns are swapped in 2025
Look for patterns where favorites lose more than expected
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np


def check_odds_swapping_2025():
    """Check if odds are swapped in 2025 data"""
    logger.info("="*80)
    logger.info("CHECKING FOR ODDS SWAPPING IN 2025")
    logger.info("="*80)
    
    df = pd.read_csv('../UFC_full_data_silver.csv')
    df['event_date'] = pd.to_datetime(df['event_date'])
    
    # Get 2025 fights with odds
    df_2025 = df[df['event_date'].dt.year == 2025].copy()
    df_2025_with_odds = df_2025[
        df_2025['f_1_odds'].notna() & 
        df_2025['f_2_odds'].notna()
    ].copy()
    
    df_2025_with_odds['f_1_odds_num'] = pd.to_numeric(df_2025_with_odds['f_1_odds'], errors='coerce')
    df_2025_with_odds['f_2_odds_num'] = pd.to_numeric(df_2025_with_odds['f_2_odds'], errors='coerce')
    
    # Check current favorite win rate
    df_2025_with_odds['f1_is_favorite'] = df_2025_with_odds['f_1_odds_num'] < df_2025_with_odds['f_2_odds_num']
    df_2025_with_odds['f1_wins'] = (df_2025_with_odds['winner'] == df_2025_with_odds['f_1_name'])
    
    favorite_wins = 0
    favorite_total = 0
    
    for idx, row in df_2025_with_odds.iterrows():
        if row['f1_is_favorite']:
            favorite_total += 1
            if row['f1_wins']:
                favorite_wins += 1
        else:
            favorite_total += 1
            if not row['f1_wins']:
                favorite_wins += 1
    
    current_favorite_win_rate = (favorite_wins / favorite_total * 100) if favorite_total > 0 else 0
    
    logger.info("\nCurrent 2025 Favorite Win Rate: {current_favorite_win_rate:.1f}%")
    logger.info("  Favorites won: {favorite_wins} out of {favorite_total}")
    
    # Now check if swapping odds would improve things
    logger.info("\n" + "="*80)
    logger.info("TESTING: What if odds columns are swapped?")
    logger.info("="*80)
    
    # Swap the odds
    df_2025_swapped = df_2025_with_odds.copy()
    df_2025_swapped['f_1_odds_num'] = df_2025_with_odds['f_2_odds_num']
    df_2025_swapped['f_2_odds_num'] = df_2025_with_odds['f_1_odds_num']
    
    df_2025_swapped['f1_is_favorite'] = df_2025_swapped['f_1_odds_num'] < df_2025_swapped['f_2_odds_num']
    
    swapped_favorite_wins = 0
    swapped_favorite_total = 0
    
    for idx, row in df_2025_swapped.iterrows():
        if row['f1_is_favorite']:
            swapped_favorite_total += 1
            if row['f1_wins']:
                swapped_favorite_wins += 1
        else:
            swapped_favorite_total += 1
            if not row['f1_wins']:
                swapped_favorite_wins += 1
    
    swapped_favorite_win_rate = (swapped_favorite_wins / swapped_favorite_total * 100) if swapped_favorite_total > 0 else 0
    
    logger.info("\nSwapped 2025 Favorite Win Rate: {swapped_favorite_win_rate:.1f}%")
    logger.info("  Favorites won: {swapped_favorite_wins} out of {swapped_favorite_total}")
    
    # Compare
    logger.info("\n" + "="*80)
    logger.info("COMPARISON")
    logger.info("="*80)
    logger.info("Current (as-is): {current_favorite_win_rate:.1f}%")
    logger.info("Swapped: {swapped_favorite_win_rate:.1f}%")
    logger.info("Difference: {swapped_favorite_win_rate - current_favorite_win_rate:.1f}%")
    
    if swapped_favorite_win_rate > current_favorite_win_rate + 5:
        logger.info("\n⚠️  WARNING: Swapping odds improves favorite win rate by {swapped_favorite_win_rate - current_favorite_win_rate:.1f}%")
        logger.info("   This suggests odds might be swapped!")
    
    # Check specific fighters who should be favorites
    logger.info("\n" + "="*80)
    logger.info("CHECKING TOP FIGHTERS (should usually be favorites)")
    logger.info("="*80)
    
    top_fighters = ['Merab', 'Islam', 'Jon Jones', 'Alex Pereira', 'Leon Edwards', 
                    'Tom Aspinall', 'Ilia Topuria', 'Sean O\'Malley']
    
    issues = []
    
    for fighter_name in top_fighters:
        fighter_fights = df_2025_with_odds[
            (df_2025_with_odds['f_1_name'].str.contains(fighter_name, case=False, na=False)) |
            (df_2025_with_odds['f_2_name'].str.contains(fighter_name, case=False, na=False))
        ].copy()
        
        if len(fighter_fights) == 0:
            continue
        
        logger.info("\n{fighter_name}:")
        for idx, row in fighter_fights.iterrows():
            is_f1 = fighter_name.lower() in row['f_1_name'].lower()
            fighter_odds = row['f_1_odds_num'] if is_f1 else row['f_2_odds_num']
            opponent_odds = row['f_2_odds_num'] if is_f1 else row['f_1_odds_num']
            opponent_name = row['f_2_name'] if is_f1 else row['f_1_name']
            winner = row['winner']
            
            is_favorite = fighter_odds < opponent_odds
            
            logger.info("  vs {opponent_name}:")
            logger.info("    Fighter odds: {fighter_odds:.2f}, Opponent odds: {opponent_odds:.2f}")
            logger.info("    {'✅ Favorite' if is_favorite else '❌ Underdog'}")
            logger.info("    Winner: {winner}")
            
            if not is_favorite and fighter_name.lower() in winner.lower():
                logger.info("    ⚠️  Won as underdog - suspicious!")
                issues.append({
                    'fighter': fighter_name,
                    'opponent': opponent_name,
                    'fighter_odds': fighter_odds,
                    'opponent_odds': opponent_odds,
                    'date': row['event_date']
                })
    
    # Summary
    logger.info("\n" + "="*80)
    logger.info("SUMMARY")
    logger.info("="*80)
    
    if swapped_favorite_win_rate > current_favorite_win_rate + 5:
        logger.info("\n❌ STRONG EVIDENCE: Odds columns appear to be SWAPPED in 2025!")
        logger.info("   Current favorite win rate: {current_favorite_win_rate:.1f}%")
        logger.info("   Swapped favorite win rate: {swapped_favorite_win_rate:.1f}%")
        logger.info("   Improvement: +{swapped_favorite_win_rate - current_favorite_win_rate:.1f}%")
        logger.info("\n   Recommendation: Swap f_1_odds and f_2_odds columns for 2025 data")
    else:
        logger.info("\n✅ Odds appear to be correct (or only partially swapped)")
        logger.info("   Current favorite win rate: {current_favorite_win_rate:.1f}%")
        logger.info("   Swapped favorite win rate: {swapped_favorite_win_rate:.1f}%")
        logger.info("   Difference: {swapped_favorite_win_rate - current_favorite_win_rate:.1f}%")
    
    if len(issues) > 0:
        logger.info("\n⚠️  Found {len(issues)} suspicious cases where top fighters won as underdogs:")
        for issue in issues:
            logger.info("  {issue['fighter']} vs {issue['opponent']} ({issue['date'].strftime('%Y-%m-%d')})")
            logger.info("    {issue['fighter']} odds: {issue['fighter_odds']:.2f}, Opponent: {issue['opponent_odds']:.2f}")
    
    return current_favorite_win_rate, swapped_favorite_win_rate, issues


if __name__ == "__main__":
    current, swapped, issues = check_odds_swapping_2025()
    
    if swapped > current + 5:
        logger.info("\n⚠️  RECOMMENDATION: Swap f_1_odds and f_2_odds columns for 2025 data!")

