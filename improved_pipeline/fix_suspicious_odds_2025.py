"""
Fix suspicious odds in 2025 data
Focus on verifying the 26 suspicious fights we found
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import requests
from bs4 import BeautifulSoup
from scrape_bestfightodds_2025_working import parse_fight_odds_from_table, american_to_decimal
import re
import time


def get_fighter_page_url(fighter_name):
    """Get BestFightOdds URL for a fighter"""
    base_url = "https://www.bestfightodds.com"
    slug = fighter_name.lower().replace(' ', '-').replace("'", '').replace('.', '')
    slug = re.sub(r'[^a-z0-9\-]', '', slug)
    return f"{base_url}/fighters/{slug}"


def verify_and_fix_suspicious_odds():
    """
    Verify suspicious odds by checking BestFightOdds
    Focus on fights that already have odds but might be wrong
    """
    logger.info("="*80)
    logger.info("VERIFYING AND FIXING SUSPICIOUS 2025 ODDS")
    logger.info("="*80)
    
    # Load data
    df = pd.read_csv('../UFC_full_data_silver.csv')
    df['event_date'] = pd.to_datetime(df['event_date'])
    
    # Get 2025 fights WITH odds
    df_2025 = df[df['event_date'].dt.year == 2025].copy()
    df_2025_with_odds = df_2025[
        df_2025['f_1_odds'].notna() & 
        df_2025['f_2_odds'].notna()
    ].copy()
    
    df_2025_with_odds['f_1_odds_num'] = pd.to_numeric(df_2025_with_odds['f_1_odds'], errors='coerce')
    df_2025_with_odds['f_2_odds_num'] = pd.to_numeric(df_2025_with_odds['f_2_odds'], errors='coerce')
    
    # Find suspicious fights (underdog won with large odds difference)
    suspicious = []
    
    for idx, row in df_2025_with_odds.iterrows():
        f1_odds = row['f_1_odds_num']
        f2_odds = row['f_2_odds_num']
        
        if pd.isna(f1_odds) or pd.isna(f2_odds):
            continue
        
        f1_is_favorite = f1_odds < f2_odds
        f1_wins = (row['winner'] == row['f_1_name'])
        
        # Underdog won with large odds difference (suspicious)
        if f1_is_favorite and not f1_wins and (f2_odds - f1_odds) > 2.0:
            suspicious.append({
                'idx': idx,
                'date': row['event_date'],
                'f1': row['f_1_name'],
                'f2': row['f_2_name'],
                'f1_odds': f1_odds,
                'f2_odds': f2_odds,
                'winner': row['winner'],
                'issue': 'favorite lost with large odds difference'
            })
        elif not f1_is_favorite and f1_wins and (f1_odds - f2_odds) > 2.0:
            suspicious.append({
                'idx': idx,
                'date': row['event_date'],
                'f1': row['f_1_name'],
                'f2': row['f_2_name'],
                'f1_odds': f1_odds,
                'f2_odds': f2_odds,
                'winner': row['winner'],
                'issue': 'underdog won with large odds difference'
            })
    
    logger.info("\nFound {len(suspicious)} suspicious fights to verify")
    
    # Verify each suspicious fight
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    fixes = []
    
    for i, fight in enumerate(suspicious, 1):
        logger.info("\n[{i}/{len(suspicious)}] {fight['f1']} vs {fight['f2']} ({fight['date'].strftime('%Y-%m-%d')})")
        logger.info("  Current odds: {fight['f1_odds']:.2f} vs {fight['f2_odds']:.2f}")
        logger.info("  Winner: {fight['winner']}")
        logger.info("  Issue: {fight['issue']}")
        
        # Try to get correct odds from BestFightOdds
        f1_url = get_fighter_page_url(fight['f1'])
        f2_url = get_fighter_page_url(fight['f2'])
        
        found_correct_odds = False
        
        # Try fighter1's page
        try:
            response = requests.get(f1_url, headers=headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                f1_odds_new, f2_odds_new = parse_fight_odds_from_table(fight['f1'], fight['f2'], soup)
                
                if f1_odds_new and f2_odds_new:
                    logger.info("  ✅ Found on BestFightOdds: {f1_odds_new:.2f} vs {f2_odds_new:.2f}")
                    
                    # Check if different
                    if abs(f1_odds_new - fight['f1_odds']) > 0.3 or abs(f2_odds_new - fight['f2_odds']) > 0.3:
                        logger.info("  ⚠️  Odds differ significantly!")
                        logger.info("     Old: {fight['f1_odds']:.2f} vs {fight['f2_odds']:.2f}")
                        logger.info("     New: {f1_odds_new:.2f} vs {f2_odds_new:.2f}")
                        fixes.append({
                            'idx': fight['idx'],
                            'f1': fight['f1'],
                            'f2': fight['f2'],
                            'old_f1_odds': fight['f1_odds'],
                            'old_f2_odds': fight['f2_odds'],
                            'new_f1_odds': f1_odds_new,
                            'new_f2_odds': f2_odds_new,
                            'date': fight['date']
                        })
                        found_correct_odds = True
                    else:
                        logger.info("  ✅ Odds match (or very close) - probably correct")
        except Exception as e:
            pass
        
        if not found_correct_odds:
            # Try fighter2's page
            time.sleep(1)
            try:
                response = requests.get(f2_url, headers=headers, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    f1_odds_new, f2_odds_new = parse_fight_odds_from_table(fight['f1'], fight['f2'], soup)
                    
                    if f1_odds_new and f2_odds_new:
                        logger.info("  ✅ Found on BestFightOdds: {f1_odds_new:.2f} vs {f2_odds_new:.2f}")
                        
                        if abs(f1_odds_new - fight['f1_odds']) > 0.3 or abs(f2_odds_new - fight['f2_odds']) > 0.3:
                            logger.info("  ⚠️  Odds differ significantly!")
                            fixes.append({
                                'idx': fight['idx'],
                                'f1': fight['f1'],
                                'f2': fight['f2'],
                                'old_f1_odds': fight['f1_odds'],
                                'old_f2_odds': fight['f2_odds'],
                                'new_f1_odds': f1_odds_new,
                                'new_f2_odds': f2_odds_new,
                                'date': fight['date']
                            })
            except Exception as e:
                pass
        
        if not found_correct_odds:
            logger.info("  ❌ Could not verify on BestFightOdds (fight might not be on site)")
        
        time.sleep(2)  # Rate limiting
    
    # Apply fixes
    if fixes:
        logger.info("\n{'='*80}")
        logger.info("APPLYING {len(fixes)} FIXES")
        logger.info("{'='*80}")
        
        df_updated = df.copy()
        
        for fix in fixes:
            idx = fix['idx']
            logger.info("\nFixing: {fix['f1']} vs {fix['f2']}")
            logger.info("  Old: {fix['old_f1_odds']:.2f} vs {fix['old_f2_odds']:.2f}")
            logger.info("  New: {fix['new_f1_odds']:.2f} vs {fix['new_f2_odds']:.2f}")
            
            # Determine which fighter is f1 and f2
            if df_updated.loc[idx, 'f_1_name'] == fix['f1']:
                df_updated.loc[idx, 'f_1_odds'] = fix['new_f1_odds']
                df_updated.loc[idx, 'f_2_odds'] = fix['new_f2_odds']
            else:
                df_updated.loc[idx, 'f_1_odds'] = fix['new_f2_odds']
                df_updated.loc[idx, 'f_2_odds'] = fix['new_f1_odds']
        
        # Save
        output_path = '../UFC_full_data_silver_fixed_odds.csv'
        df_updated.to_csv(output_path, index=False)
        logger.info("\n✅ Fixed data saved to: {output_path}")
    else:
        logger.info("\n⚠️  No fixes to apply (all odds verified or couldn't find on site)")
    
    return fixes


if __name__ == "__main__":
    fixes = verify_and_fix_suspicious_odds()
    logger.info("\n✅ Verification complete!")
    logger.info("   Fixed {len(fixes)} fights")

