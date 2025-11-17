"""
Scrape 2025 UFC odds from multiple sources
Tries: BestFightOdds, OddsPortal, Tapology, ESPN, etc.
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import requests
from bs4 import BeautifulSoup
import time
import re
from datetime import datetime
from scrape_bestfightodds_2025_working import american_to_decimal


def scrape_oddsportal(fighter1_name: str, fighter2_name: str, event_date: str):
    """
    Try OddsPortal.com - aggregates odds from multiple bookmakers
    """
    base_url = "https://www.oddsportal.com"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    # OddsPortal uses search
    search_url = f"{base_url}/search"
    params = {'q': f"{fighter1_name} {fighter2_name}"}
    
    try:
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            # Parse results
            # Would need to inspect OddsPortal structure
            pass
    except Exception as e:
        pass
    
    return None, None


def scrape_tapology(fighter1_name: str, fighter2_name: str, event_date: str):
    """
    Try Tapology.com - MMA site that sometimes has odds
    """
    base_url = "https://www.tapology.com"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    # Tapology search
    search_url = f"{base_url}/search"
    params = {'q': f"{fighter1_name} vs {fighter2_name}"}
    
    try:
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            # Parse results
            pass
    except Exception as e:
        pass
    
    return None, None


def scrape_espn(fighter1_name: str, fighter2_name: str, event_date: str):
    """
    Try ESPN - sometimes has UFC odds
    """
    base_url = "https://www.espn.com/mma"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    try:
        # ESPN UFC schedule/betting page
        url = f"{base_url}/schedule"
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            # Parse results
            pass
    except Exception as e:
        pass
    
    return None, None


def scrape_sherdog(fighter1_name: str, fighter2_name: str, event_date: str):
    """
    Try Sherdog.com - MMA database, sometimes has odds
    """
    base_url = "https://www.sherdog.com"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    try:
        # Sherdog search
        search_url = f"{base_url}/search"
        params = {'q': fighter1_name}
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        # Parse results
    except Exception as e:
        pass
    
    return None, None


def scrape_action_network(fighter1_name: str, fighter2_name: str, event_date: str):
    """
    Try The Action Network - sports betting site
    """
    base_url = "https://www.actionnetwork.com"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    try:
        # Action Network UFC page
        url = f"{base_url}/mma/ufc"
        response = requests.get(url, headers=headers, timeout=10)
        # Parse results
    except Exception as e:
        pass
    
    return None, None


def scrape_draftkings_api(fighter1_name: str, fighter2_name: str, event_date: str):
    """
    Try DraftKings public API (if available)
    Note: May require API key or have rate limits
    """
    # DraftKings has a public API but it's rate-limited
    # Would need to check their API documentation
    return None, None


def scrape_all_sources(fighter1_name: str, fighter2_name: str, event_date: str):
    """
    Try all available sources and return first successful result
    """
    sources = [
        ('BestFightOdds', scrape_bestfightodds),
        ('OddsPortal', scrape_oddsportal),
        ('Tapology', scrape_tapology),
        ('ESPN', scrape_espn),
        ('Sherdog', scrape_sherdog),
        ('Action Network', scrape_action_network),
    ]
    
    for source_name, scrape_func in sources:
        try:
            logger.info("  Trying {source_name}...")
            f1_odds, f2_odds = scrape_func(fighter1_name, fighter2_name, event_date)
            if f1_odds and f2_odds:
                logger.info("  ✅ Found on {source_name}: {f1_odds:.2f} vs {f2_odds:.2f}")
                return f1_odds, f2_odds, source_name
            time.sleep(1)  # Rate limiting between sources
        except Exception as e:
            logger.info("  ❌ {source_name} failed: {e}")
            continue
    
    return None, None, None


def scrape_bestfightodds(fighter1_name: str, fighter2_name: str, event_date: str):
    """Wrapper for BestFightOdds scraper"""
    from scrape_bestfightodds_2025_working import get_fight_odds_from_bestfightodds
    return get_fight_odds_from_bestfightodds(fighter1_name, fighter2_name, event_date)


def comprehensive_odds_scraper():
    """
    Scrape odds from all available sources
    """
    logger.info("="*80)
    logger.info("COMPREHENSIVE ODDS SCRAPER - MULTIPLE SOURCES")
    logger.info("="*80)
    
    # Load data
    df = pd.read_csv('../UFC_full_data_silver.csv')
    df['event_date'] = pd.to_datetime(df['event_date'])
    
    # Get 2025 missing odds
    df_2025 = df[df['event_date'].dt.year == 2025].copy()
    missing_odds = df_2025[df_2025['f_1_odds'].isna() | df_2025['f_2_odds'].isna()].copy()
    
    logger.info("\nMissing odds: {len(missing_odds)} fights")
    logger.info("\nWill try multiple sources:")
    logger.info("  1. BestFightOdds.com (primary)")
    logger.info("  2. OddsPortal.com (aggregator)")
    logger.info("  3. Tapology.com (MMA site)")
    logger.info("  4. ESPN.com (sports)")
    logger.info("  5. Sherdog.com (MMA database)")
    logger.info("  6. Action Network (betting)")
    
    fight_updates = {}
    source_stats = {}
    
    for idx, (row_idx, row) in enumerate(missing_odds.iterrows(), 1):
        f1_name = row['f_1_name']
        f2_name = row['f_2_name']
        event_date = row['event_date']
        
        logger.info("\n[{idx}/{len(missing_odds)}] {f1_name} vs {f2_name} ({event_date.strftime('%Y-%m-%d')})")
        
        f1_odds, f2_odds, source = scrape_all_sources(f1_name, f2_name, event_date)
        
        if f1_odds and f2_odds:
            fight_updates[(f1_name, f2_name, event_date)] = (f1_odds, f2_odds)
            source_stats[source] = source_stats.get(source, 0) + 1
            logger.info("  ✅ Success from {source}")
        else:
            logger.info("  ❌ Not found on any source")
        
        time.sleep(2)  # Rate limiting
    
    # Summary
    logger.info("\n{'='*80}")
    logger.info("SUMMARY")
    logger.info("{'='*80}")
    logger.info("Total fights: {len(missing_odds)}")
    logger.info("Found odds: {len(fight_updates)}")
    logger.info("\nSources used:")
    for source, count in source_stats.items():
        logger.info("  {source}: {count} fights")
    
    # Update CSV
    if fight_updates:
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
    
    return fight_updates


if __name__ == "__main__":
    logger.info("\n⚠️  NOTE: This will try multiple sources")
    logger.info("   Some sources may not have historical odds")
    logger.info("   Some may require different parsing logic")
    logger.info("\nStarting comprehensive scrape...")
    
    updates = comprehensive_odds_scraper()

