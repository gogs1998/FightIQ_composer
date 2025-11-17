"""
Fixed comprehensive scraper using:
1. The Odds API (free tier) - CORRECTED sport key
2. BestFightOdds.com
3. Tapology.com
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import time
from datetime import datetime
from scrape_odds_api_2025 import get_odds_from_api
from scrape_bestfightodds_2025_working import get_fight_odds_from_bestfightodds
from scrape_tapology_2025_improved import search_fight_on_tapology


def scrape_from_all_sources(fighter1_name: str, fighter2_name: str, event_date: str, 
                            odds_api_key: str = '8a11abc2afa305aa82a553df38d1f2d5'):
    """
    Try all sources and return first successful result
    
    Returns: (f1_odds, f2_odds, source_name) or (None, None, None)
    """
    sources = [
        ('The Odds API', lambda: get_odds_from_api(fighter1_name, fighter2_name, event_date, odds_api_key)),
        ('BestFightOdds', lambda: get_fight_odds_from_bestfightodds(fighter1_name, fighter2_name, event_date)),
        ('Tapology', lambda: search_fight_on_tapology(fighter1_name, fighter2_name, event_date)),
    ]
    
    for source_name, scrape_func in sources:
        try:
            f1_odds, f2_odds = scrape_func()
            if f1_odds and f2_odds:
                return f1_odds, f2_odds, source_name
            time.sleep(1)  # Rate limiting between sources
        except Exception as e:
            continue
    
    return None, None, None


def comprehensive_scrape_2025(max_fights: int = None):
    """
    Scrape all missing 2025 odds using all available sources
    """
    logger.info("="*80)
    logger.info("COMPREHENSIVE ODDS SCRAPER - ALL SOURCES")
    logger.info("="*80)
    logger.info("\nSources:")
    logger.info("  1. The Odds API (free tier - 500 requests/month)")
    logger.info("  2. BestFightOdds.com (free)")
    logger.info("  3. Tapology.com (free)")
    
    api_key = '8a11abc2afa305aa82a553df38d1f2d5'
    
    # Load data
    df = pd.read_csv('../UFC_full_data_silver.csv')
    df['event_date'] = pd.to_datetime(df['event_date'])
    
    # Get 2025 missing odds
    df_2025 = df[df['event_date'].dt.year == 2025].copy()
    missing_odds = df_2025[df_2025['f_1_odds'].isna() | df_2025['f_2_odds'].isna()].copy().sort_values('event_date')
    
    logger.info("\nMissing odds: {len(missing_odds)} fights")
    
    if max_fights:
        missing_odds = missing_odds.head(max_fights)
        logger.info("Limiting to first {max_fights} fights for testing")
    
    # Prioritize: Try Odds API first (most reliable), then BestFightOdds, then Tapology
    fight_updates = {}
    source_stats = {}
    api_requests_used = 0
    max_api_requests = 500  # Free tier limit
    
    for idx, (row_idx, row) in enumerate(missing_odds.iterrows(), 1):
        f1_name = row['f_1_name']
        f2_name = row['f_2_name']
        event_date = row['event_date']
        
        logger.info("\n[{idx}/{len(missing_odds)}] {f1_name} vs {f2_name} ({event_date.strftime('%Y-%m-%d')})")
        
        # Check API limit
        if api_requests_used >= max_api_requests:
            logger.info("  ⚠️  API limit reached, skipping Odds API")
            # Try other sources only
            f1_odds, f2_odds, source = scrape_from_all_sources(
                f1_name, f2_name, event_date, odds_api_key=None  # Skip API
            )
        else:
            f1_odds, f2_odds, source = scrape_from_all_sources(f1_name, f2_name, event_date, api_key)
            if source == 'The Odds API':
                api_requests_used += 1
        
        if f1_odds and f2_odds:
            fight_updates[(f1_name, f2_name, event_date)] = (f1_odds, f2_odds)
            source_stats[source] = source_stats.get(source, 0) + 1
            logger.info("  ✅ Found on {source}: {f1_odds:.2f} vs {f2_odds:.2f}")
        else:
            logger.info("  ❌ Not found on any source")
        
        # Rate limiting
        time.sleep(1.5)
    
    # Update CSV
    if fight_updates:
        logger.info("\n{'='*80}")
        logger.info("UPDATING {len(fight_updates)} FIGHTS")
        logger.info("{'='*80}")
        
        df_updated = df.copy()
        
        for (f1_name, f2_name, event_date), (f1_odds, f2_odds) in fight_updates.items():
            mask = (
                (df_updated['f_1_name'] == f1_name) & 
                (df_updated['f_2_name'] == f2_name) &
                (pd.to_datetime(df_updated['event_date']).dt.date == pd.to_datetime(event_date).date())
            ) | (
                (df_updated['f_1_name'] == f2_name) & 
                (df_updated['f_2_name'] == f1_name) &
                (pd.to_datetime(df_updated['event_date']).dt.date == pd.to_datetime(event_date).date())
            )
            
            if mask.sum() > 0:
                idx = df_updated[mask].index[0]
                if df_updated.loc[idx, 'f_1_name'] == f1_name:
                    df_updated.loc[idx, 'f_1_odds'] = f1_odds
                    df_updated.loc[idx, 'f_2_odds'] = f2_odds
                else:
                    df_updated.loc[idx, 'f_1_odds'] = f2_odds
                    df_updated.loc[idx, 'f_2_odds'] = f1_odds
        
        output_path = '../UFC_full_data_silver_updated_odds.csv'
        df_updated.to_csv(output_path, index=False)
        logger.info("\n✅ Updated data saved to: {output_path}")
    
    # Summary
    logger.info("\n{'='*80}")
    logger.info("SUMMARY")
    logger.info("{'='*80}")
    logger.info("Total fights processed: {len(missing_odds)}")
    logger.info("Successfully scraped: {len(fight_updates)}")
    logger.info("\nSources used:")
    for source, count in source_stats.items():
        logger.info("  {source}: {count} fights")
    logger.info("\nAPI requests used: {api_requests_used}/{max_api_requests}")
    
    return fight_updates


if __name__ == "__main__":
    logger.info("\n⚠️  This will use:")
    logger.info("  - The Odds API (free tier: 500 requests/month)")
    logger.info("  - BestFightOdds.com (free)")
    logger.info("  - Tapology.com (free)")
    logger.info("\nStarting comprehensive scrape...")
    
    # Test with 10 fights first
    updates = comprehensive_scrape_2025(max_fights=10)
    
    logger.info("\n✅ Test complete!")
    logger.info("   Found odds for {len(updates)} fights")
    logger.info("\nIf successful, run without max_fights limit to scrape all 152 fights")

