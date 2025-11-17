"""
Scrape 2025 UFC odds using The Odds API (free tier)
API Key: 8a11abc2afa305aa82a553df38d1f2d5
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import requests
import time
from datetime import datetime
import json


def get_odds_from_api(fighter1_name: str, fighter2_name: str, event_date: str, api_key: str):
    """
    Get odds from The Odds API
    
    Free tier limits:
    - 500 requests/month
    - Historical data available
    """
    base_url = "https://api.the-odds-api.com/v4"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    # Format date for API
    date_str = pd.to_datetime(event_date).strftime('%Y-%m-%dT%H:%M:%SZ')
    
    # Get upcoming events
    # The Odds API endpoint for MMA (correct sport key)
    url = f"{base_url}/sports/mma_mixed_martial_arts/odds"
    params = {
        'apiKey': api_key,
        'dateFormat': 'iso',
        'markets': 'h2h',  # Head-to-head (moneyline)
        'regions': 'us',  # US bookmakers
        'oddsFormat': 'decimal'  # We want decimal odds
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            # Search for our fight
            for event in data:
                # Check event date
                event_date_api = pd.to_datetime(event.get('commence_time', ''))
                event_date_target = pd.to_datetime(event_date)
                
                # Handle timezone issues
                if hasattr(event_date_api, 'tz') and event_date_api.tz is not None:
                    event_date_api = event_date_api.tz_localize(None) if event_date_api.tz is not None else event_date_api
                if hasattr(event_date_target, 'tz') and event_date_target.tz is not None:
                    event_date_target = event_date_target.tz_localize(None)
                
                # Compare dates (within 7 days)
                date_diff = abs((event_date_api.date() - event_date_target.date()).days)
                if date_diff > 7:
                    continue  # Skip if date doesn't match
                
                # Check bookmakers
                for bookmaker in event.get('bookmakers', []):
                    markets = bookmaker.get('markets', [])
                    for market in markets:
                        if market.get('key') == 'h2h':
                            outcomes = market.get('outcomes', [])
                            
                            if len(outcomes) == 2:
                                # Try to match fighters
                                outcome1_name = outcomes[0].get('name', '').lower()
                                outcome2_name = outcomes[1].get('name', '').lower()
                                
                                f1_match = fighter1_name.lower() in outcome1_name or fighter1_name.lower() in outcome2_name
                                f2_match = fighter2_name.lower() in outcome1_name or fighter2_name.lower() in outcome2_name
                                
                                if f1_match and f2_match:
                                    # Found the fight!
                                    # Match fighters to outcomes
                                    if fighter1_name.lower() in outcome1_name:
                                        f1_odds = outcomes[0].get('price')
                                        f2_odds = outcomes[1].get('price')
                                    else:
                                        f1_odds = outcomes[1].get('price')
                                        f2_odds = outcomes[0].get('price')
                                    
                                    if f1_odds and f2_odds:
                                        return f1_odds, f2_odds
        
        # Check API response for errors
        elif response.status_code == 401:
            logger.info("  ❌ API key invalid")
        elif response.status_code == 429:
            logger.info("  ⚠️  Rate limit exceeded")
        else:
            logger.info("  ❌ API error: {response.status_code}")
            logger.info("     Response: {response.text[:200]}")
    
    except Exception as e:
        logger.info("  Error: {e}")
    
    return None, None


def scrape_odds_api_2025(api_key: str = '8a11abc2afa305aa82a553df38d1f2d5'):
    """
    Scrape 2025 odds using The Odds API
    """
    logger.info("="*80)
    logger.info("SCRAPING 2025 ODDS USING THE ODDS API")
    logger.info("="*80)
    logger.info("\nAPI Key: {api_key[:10]}...")
    logger.info("Free tier: 500 requests/month")
    
    # Load data
    df = pd.read_csv('../UFC_full_data_silver.csv')
    df['event_date'] = pd.to_datetime(df['event_date'])
    
    # Get 2025 missing odds
    df_2025 = df[df['event_date'].dt.year == 2025].copy()
    missing_odds = df_2025[df_2025['f_1_odds'].isna() | df_2025['f_2_odds'].isna()].copy()
    
    logger.info("\nMissing odds: {len(missing_odds)} fights")
    logger.info("⚠️  Note: Free tier has 500 requests/month limit")
    
    if len(missing_odds) > 500:
        logger.info("⚠️  WARNING: {len(missing_odds)} fights exceeds free tier limit!")
        logger.info("   Will process first 500 fights")
        missing_odds = missing_odds.head(500)
    
    fight_updates = {}
    successful = 0
    failed = 0
    
    for idx, (row_idx, row) in enumerate(missing_odds.iterrows(), 1):
        f1_name = row['f_1_name']
        f2_name = row['f_2_name']
        event_date = row['event_date']
        
        logger.info("\n[{idx}/{len(missing_odds)}] {f1_name} vs {f2_name} ({event_date.strftime('%Y-%m-%d')})")
        
        f1_odds, f2_odds = get_odds_from_api(f1_name, f2_name, event_date, api_key)
        
        if f1_odds and f2_odds:
            fight_updates[(f1_name, f2_name, event_date)] = (f1_odds, f2_odds)
            successful += 1
            logger.info("  ✅ Found: {f1_odds:.2f} vs {f2_odds:.2f}")
        else:
            failed += 1
            logger.info("  ❌ Not found")
        
        # Rate limiting (free tier: ~1 request/second)
        time.sleep(1.2)
    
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
                logger.info("✅ Updated: {f1_name} vs {f2_name}")
        
        output_path = '../UFC_full_data_silver_updated_odds.csv'
        df_updated.to_csv(output_path, index=False)
        logger.info("\n✅ Updated data saved to: {output_path}")
    
    # Summary
    logger.info("\n{'='*80}")
    logger.info("SUMMARY")
    logger.info("{'='*80}")
    logger.info("Total fights: {len(missing_odds)}")
    logger.info("Successfully scraped: {successful}")
    logger.info("Failed: {failed}")
    logger.info("Success rate: {successful/len(missing_odds)*100:.1f}%")
    logger.info("\nAPI requests used: {len(missing_odds)}")
    logger.info("Remaining (free tier): {500 - len(missing_odds)}")
    
    return fight_updates


if __name__ == "__main__":
    updates = scrape_odds_api_2025()

