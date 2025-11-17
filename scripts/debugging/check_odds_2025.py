"""
Check if odds are swapped/mixed up in 2025 data
Check Merab specifically - he should always be favorite
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np


def check_merab_odds_2025():
    """Check Merab's fights in 2025 - he should always be favorite"""
    logger.info("="*80)
    logger.info("CHECKING MERAB ODDS IN 2025")
    logger.info("="*80)
    
    df = pd.read_csv('../UFC_full_data_silver.csv')
    df['event_date'] = pd.to_datetime(df['event_date'])
    
    # Get 2025 fights
    df_2025 = df[df['event_date'].dt.year == 2025].copy()
    
    # Find Merab fights
    merab_mask = (df_2025['f_1_name'].str.contains('Merab', case=False, na=False) |
                  df_2025['f_2_name'].str.contains('Merab', case=False, na=False))
    
    merab_fights = df_2025[merab_mask].copy()
    
    logger.info("\nFound {len(merab_fights)} Merab fights in 2025")
    logger.info("\n" + "="*80)
    logger.info("MERAB FIGHTS DETAILS:")
    logger.info("="*80)
    
    issues = []
    
    for idx, row in merab_fights.iterrows():
        f1_name = row['f_1_name']
        f2_name = row['f_2_name']
        f1_odds = pd.to_numeric(row['f_1_odds'], errors='coerce')
        f2_odds = pd.to_numeric(row['f_2_odds'], errors='coerce')
        winner = row['winner']
        event_date = row['event_date']
        
        is_f1_merab = 'Merab' in f1_name
        is_f2_merab = 'Merab' in f2_name
        
        logger.info("\n{event_date.strftime('%Y-%m-%d')}: {f1_name} vs {f2_name}")
        logger.info("  Winner: {winner}")
        
        if pd.notna(f1_odds) and pd.notna(f2_odds):
            logger.info("  f1_odds: {f1_odds:.2f} | f2_odds: {f2_odds:.2f}")
            
            # Check if Merab is favorite (lower odds = favorite)
            if is_f1_merab:
                merab_odds = f1_odds
                opponent_odds = f2_odds
                merab_is_favorite = f1_odds < f2_odds
                logger.info("  Merab is f1, odds: {merab_odds:.2f}")
                logger.info("  Opponent is f2, odds: {opponent_odds:.2f}")
            else:
                merab_odds = f2_odds
                opponent_odds = f1_odds
                merab_is_favorite = f2_odds < f1_odds
                logger.info("  Merab is f2, odds: {merab_odds:.2f}")
                logger.info("  Opponent is f1, odds: {opponent_odds:.2f}")
            
            if merab_is_favorite:
                logger.info("  ✅ Merab is favorite (correct)")
            else:
                logger.info("  ❌ Merab is UNDERDOG (should be favorite!)")
                issues.append({
                    'date': event_date,
                    'f1': f1_name,
                    'f2': f2_name,
                    'f1_odds': f1_odds,
                    'f2_odds': f2_odds,
                    'merab_position': 'f1' if is_f1_merab else 'f2',
                    'merab_odds': merab_odds,
                    'opponent_odds': opponent_odds
                })
        else:
            logger.info("  ⚠️  Missing odds")
    
    # Check for odds swapping pattern
    logger.info("\n" + "="*80)
    logger.info("CHECKING FOR ODDS SWAPPING PATTERN IN 2025")
    logger.info("="*80)
    
    # Get all 2025 fights with odds
    df_2025_with_odds = df_2025[
        df_2025['f_1_odds'].notna() & 
        df_2025['f_2_odds'].notna()
    ].copy()
    
    df_2025_with_odds['f_1_odds_num'] = pd.to_numeric(df_2025_with_odds['f_1_odds'], errors='coerce')
    df_2025_with_odds['f_2_odds_num'] = pd.to_numeric(df_2025_with_odds['f_2_odds'], errors='coerce')
    
    # Check if winner matches favorite
    df_2025_with_odds['f1_is_favorite'] = df_2025_with_odds['f_1_odds_num'] < df_2025_with_odds['f_2_odds_num']
    df_2025_with_odds['f1_wins'] = (df_2025_with_odds['winner'] == df_2025_with_odds['f_1_name'])
    
    # Calculate favorite win rate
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
    
    favorite_win_rate = (favorite_wins / favorite_total * 100) if favorite_total > 0 else 0
    
    logger.info("\n2025 Favorite Win Rate: {favorite_win_rate:.1f}%")
    logger.info("  Favorites won: {favorite_wins} out of {favorite_total}")
    
    if favorite_win_rate < 50:
        logger.info("\n⚠️  WARNING: Favorites winning less than 50%!")
        logger.info("   This suggests odds might be swapped!")
    
    # Compare with 2024
    df_2024 = df[df['event_date'].dt.year == 2024].copy()
    df_2024_with_odds = df_2024[
        df_2024['f_1_odds'].notna() & 
        df_2024['f_2_odds'].notna()
    ].copy()
    
    df_2024_with_odds['f_1_odds_num'] = pd.to_numeric(df_2024_with_odds['f_1_odds'], errors='coerce')
    df_2024_with_odds['f_2_odds_num'] = pd.to_numeric(df_2024_with_odds['f_2_odds'], errors='coerce')
    df_2024_with_odds['f1_is_favorite'] = df_2024_with_odds['f_1_odds_num'] < df_2024_with_odds['f_2_odds_num']
    df_2024_with_odds['f1_wins'] = (df_2024_with_odds['winner'] == df_2024_with_odds['f_1_name'])
    
    favorite_wins_2024 = 0
    favorite_total_2024 = 0
    
    for idx, row in df_2024_with_odds.iterrows():
        if row['f1_is_favorite']:
            favorite_total_2024 += 1
            if row['f1_wins']:
                favorite_wins_2024 += 1
        else:
            favorite_total_2024 += 1
            if not row['f1_wins']:
                favorite_wins_2024 += 1
    
    favorite_win_rate_2024 = (favorite_wins_2024 / favorite_total_2024 * 100) if favorite_total_2024 > 0 else 0
    
    logger.info("\n2024 Favorite Win Rate: {favorite_win_rate_2024:.1f}%")
    logger.info("  Favorites won: {favorite_wins_2024} out of {favorite_total_2024}")
    
    logger.info("\n" + "="*80)
    logger.info("COMPARISON")
    logger.info("="*80)
    logger.info("2024 Favorite Win Rate: {favorite_win_rate_2024:.1f}%")
    logger.info("2025 Favorite Win Rate: {favorite_win_rate:.1f}%")
    logger.info("Difference: {favorite_win_rate_2024 - favorite_win_rate:.1f}%")
    
    if favorite_win_rate < 45 and favorite_win_rate_2024 > 60:
        logger.info("\n❌ STRONG EVIDENCE: Odds are likely swapped in 2025!")
        logger.info("   Favorites should win ~60-70% of the time")
        logger.info("   But in 2025 they're only winning {favorite_win_rate:.1f}%")
    
    # Summary
    logger.info("\n" + "="*80)
    logger.info("SUMMARY")
    logger.info("="*80)
    
    if len(issues) > 0:
        logger.info("\n❌ Found {len(issues)} Merab fights where he's listed as underdog:")
        for issue in issues:
            logger.info("  {issue['date'].strftime('%Y-%m-%d')}: {issue['f1']} vs {issue['f2']}")
            logger.info("    Merab odds: {issue['merab_odds']:.2f}, Opponent odds: {issue['opponent_odds']:.2f}")
    else:
        logger.info("\n✅ All Merab fights show him as favorite (or missing odds)")
    
    return issues, favorite_win_rate, favorite_win_rate_2024


if __name__ == "__main__":
    issues, fav_2025, fav_2024 = check_merab_odds_2025()
    
    if fav_2025 < 50:
        logger.info("\n⚠️  RECOMMENDATION: Check if odds columns are swapped in 2025 data!")

