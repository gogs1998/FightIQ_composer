"""
Scrape 2025 UFC betting odds from multiple sources
This will fix missing and incorrect odds for 2025 fights
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import requests
from bs4 import BeautifulSoup
import time
import re
from datetime import datetime
import json


def scrape_odds_from_bestfightodds(fighter1_name: str, fighter2_name: str, event_date: str):
    """
    Scrape odds from BestFightOdds.com
    This is a common source for UFC betting odds
    """
    # BestFightOdds uses URLs like: /fighters/fighter-name-vs-opponent-name
    # We'll need to search for the fight
    
    # Clean names for URL
    fighter1_clean = fighter1_name.lower().replace(' ', '-')
    fighter2_clean = fighter2_name.lower().replace(' ', '-')
    
    # Try to find the fight page
    search_url = f"https://www.bestfightodds.com/search?query={fighter1_name.replace(' ', '+')}"
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(search_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            # Parse odds from the page
            # This is a simplified version - actual parsing would need to inspect the site structure
            pass
    except Exception as e:
        logger.info("Error scraping BestFightOdds: {e}")
    
    return None, None


def scrape_odds_from_espn(fighter1_name: str, fighter2_name: str, event_date: str):
    """
    Scrape odds from ESPN (they sometimes have UFC odds)
    """
    # ESPN UFC page structure
    try:
        url = "https://www.espn.com/mma/schedule"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            # Parse fight odds
            # Would need to inspect ESPN's structure
            pass
    except Exception as e:
        logger.info("Error scraping ESPN: {e}")
    
    return None, None


def scrape_odds_from_odds_api(fighter1_name: str, fighter2_name: str, event_date: str, api_key: str = None):
    """
    Use The Odds API (requires API key)
    This is a paid service but very reliable
    """
    if not api_key:
        logger.info("Odds API requires an API key. Get one from https://the-odds-api.com/")
        return None, None
    
    try:
        # Format date for API
        date_str = pd.to_datetime(event_date).strftime('%Y-%m-%d')
        
        # The Odds API endpoint
        url = f"https://api.the-odds-api.com/v4/sports/mma_ufc/odds"
        params = {
            'apiKey': api_key,
            'dateFormat': 'iso',
            'markets': 'h2h'  # Head-to-head
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            # Find matching fight
            for event in data:
                # Match fighters and date
                # Return odds
                pass
    except Exception as e:
        logger.info("Error using Odds API: {e}")
    
    return None, None


def scrape_odds_from_ufcstats(fighter1_name: str, fighter2_name: str, event_date: str):
    """
    UFCStats.com sometimes has odds data
    """
    try:
        # UFCStats uses URLs like: /events/event-name
        # Need to find event first, then fight
        pass
    except Exception as e:
        logger.info("Error scraping UFCStats: {e}")
    
    return None, None


def manual_odds_entry():
    """
    Manual entry interface for odds
    Useful when scraping fails or for verification
    """
    logger.info("\n" + "="*80)
    logger.info("MANUAL ODDS ENTRY")
    logger.info("="*80)
    logger.info("Enter odds manually for fights where scraping failed")
    logger.info("Format: Enter odds as decimal (e.g., 1.50 for -200, 2.50 for +150)")
    logger.info("Press Enter to skip a fight")
    logger.info("="*80)
    
    return {}


def update_odds_in_dataframe(df: pd.DataFrame, fight_updates: dict):
    """
    Update odds in the dataframe
    
    fight_updates format:
    {
        (f1_name, f2_name, event_date): (f1_odds, f2_odds),
        ...
    }
    """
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
            # Determine which fighter is f1 and f2
            if df_updated.loc[idx, 'f_1_name'] == f1_name:
                df_updated.loc[idx, 'f_1_odds'] = f1_odds
                df_updated.loc[idx, 'f_2_odds'] = f2_odds
            else:
                df_updated.loc[idx, 'f_1_odds'] = f2_odds
                df_updated.loc[idx, 'f_2_odds'] = f1_odds
            logger.info("Updated: {f1_name} vs {f2_name} ({event_date})")
        else:
            logger.info("Warning: Could not find fight: {f1_name} vs {f2_name} ({event_date})")
    
    return df_updated


def scrape_all_2025_odds(data_path: str = '../UFC_full_data_silver.csv', 
                         output_path: str = '../UFC_full_data_silver_updated_odds.csv',
                         use_api: bool = False, api_key: str = None):
    """
    Main function to scrape and update all 2025 odds
    """
    logger.info("="*80)
    logger.info("SCRAPING 2025 UFC BETTING ODDS")
    logger.info("="*80)
    
    # Load data
    logger.info("\nLoading data...")
    df = pd.read_csv(data_path)
    df['event_date'] = pd.to_datetime(df['event_date'])
    
    # Get 2025 fights
    df_2025 = df[df['event_date'].dt.year == 2025].copy()
    
    logger.info("\n2025 Fights Analysis:")
    total = len(df_2025)
    has_odds = df_2025['f_1_odds'].notna() & df_2025['f_2_odds'].notna()
    missing_odds = df_2025[~has_odds].copy()
    
    logger.info("  Total fights: {total}")
    logger.info("  With odds: {has_odds.sum()} ({has_odds.sum()/total*100:.1f}%)")
    logger.info("  Missing odds: {len(missing_odds)} ({len(missing_odds)/total*100:.1f}%)")
    
    # Check for suspicious odds (like Merab case)
    logger.info("\n" + "="*80)
    logger.info("CHECKING FOR SUSPICIOUS ODDS")
    logger.info("="*80)
    
    df_2025_with_odds = df_2025[has_odds].copy()
    df_2025_with_odds['f_1_odds_num'] = pd.to_numeric(df_2025_with_odds['f_1_odds'], errors='coerce')
    df_2025_with_odds['f_2_odds_num'] = pd.to_numeric(df_2025_with_odds['f_2_odds'], errors='coerce')
    
    suspicious_fights = []
    
    # Check for fights where underdog won with very high confidence
    for idx, row in df_2025_with_odds.iterrows():
        f1_odds = row['f_1_odds_num']
        f2_odds = row['f_2_odds_num']
        
        if pd.isna(f1_odds) or pd.isna(f2_odds):
            continue
        
        f1_is_favorite = f1_odds < f2_odds
        f1_wins = (row['winner'] == row['f_1_name'])
        
        # If favorite lost by a lot (odds difference > 2.0)
        if f1_is_favorite and not f1_wins and (f2_odds - f1_odds) > 2.0:
            suspicious_fights.append({
                'date': row['event_date'],
                'f1': row['f_1_name'],
                'f2': row['f_2_name'],
                'f1_odds': f1_odds,
                'f_2_odds': f2_odds,
                'winner': row['winner'],
                'issue': 'favorite lost with large odds difference'
            })
        elif not f1_is_favorite and f1_wins and (f1_odds - f2_odds) > 2.0:
            suspicious_fights.append({
                'date': row['event_date'],
                'f1': row['f_1_name'],
                'f2': row['f_2_name'],
                'f1_odds': f1_odds,
                'f_2_odds': f2_odds,
                'winner': row['winner'],
                'issue': 'underdog won with large odds difference'
            })
    
    if suspicious_fights:
        logger.info("\nFound {len(suspicious_fights)} suspicious fights:")
        for fight in suspicious_fights[:10]:  # Show first 10
            logger.info("  {fight['date'].strftime('%Y-%m-%d')}: {fight['f1']} ({fight['f1_odds']:.2f}) vs {fight['f2']} ({fight['f_2_odds']:.2f})")
            logger.info("    Winner: {fight['winner']} | Issue: {fight['issue']}")
    
    # Scrape missing odds
    logger.info("\n" + "="*80)
    logger.info("SCRAPING MISSING ODDS")
    logger.info("="*80)
    logger.info("\nNeed to scrape odds for {len(missing_odds)} fights")
    logger.info("\nNote: This requires:")
    logger.info("  1. Web scraping setup (BeautifulSoup, requests)")
    logger.info("  2. API keys for paid services (The Odds API)")
    logger.info("  3. Or manual entry")
    
    fight_updates = {}
    
    if use_api and api_key:
        logger.info("\nUsing API to scrape odds...")
        for idx, row in missing_odds.iterrows():
            f1_name = row['f_1_name']
            f2_name = row['f_2_name']
            event_date = row['event_date']
            
            logger.info("\nScraping: {f1_name} vs {f2_name} ({event_date.strftime('%Y-%m-%d')})")
            
            # Try different sources
            f1_odds, f2_odds = scrape_odds_from_odds_api(f1_name, f2_name, event_date, api_key)
            
            if f1_odds and f2_odds:
                fight_updates[(f1_name, f2_name, event_date)] = (f1_odds, f2_odds)
                logger.info("  ✅ Found odds: {f1_odds:.2f} vs {f2_odds:.2f}")
            else:
                logger.info("  ❌ Could not find odds")
            
            time.sleep(1)  # Rate limiting
    else:
        logger.info("\n⚠️  API scraping not enabled or no API key provided")
        logger.info("   Options:")
        logger.info("   1. Get API key from https://the-odds-api.com/")
        logger.info("   2. Use manual entry (see manual_odds_entry function)")
        logger.info("   3. Scrape from public sites (may violate ToS)")
    
    # Update dataframe
    if fight_updates:
        logger.info("\nUpdating {len(fight_updates)} fights with new odds...")
        df_updated = update_odds_in_dataframe(df, fight_updates)
        
        # Save updated data
        df_updated.to_csv(output_path, index=False)
        logger.info("\n✅ Updated data saved to: {output_path}")
    else:
        logger.info("\n⚠️  No odds updates to apply")
    
    # Summary
    logger.info("\n" + "="*80)
    logger.info("SUMMARY")
    logger.info("="*80)
    logger.info("Total 2025 fights: {total}")
    logger.info("Fights with odds: {has_odds.sum()}")
    logger.info("Fights missing odds: {len(missing_odds)}")
    logger.info("Suspicious odds found: {len(suspicious_fights)}")
    logger.info("Odds updated: {len(fight_updates)}")
    
    return df, fight_updates, suspicious_fights


if __name__ == "__main__":
    logger.info("\n⚠️  IMPORTANT: This script requires:")
    logger.info("  1. API keys for reliable odds sources (The Odds API)")
    logger.info("  2. Or manual verification and entry")
    logger.info("  3. Web scraping may violate terms of service")
    logger.info("\nFor now, this is a template. You'll need to:")
    logger.info("  1. Get API keys or set up scraping")
    logger.info("  2. Implement the actual scraping logic")
    logger.info("  3. Or manually verify and update odds")
    
    # Run analysis
    df, updates, suspicious = scrape_all_2025_odds(
        use_api=False,  # Set to True if you have API key
        api_key=None    # Add your API key here
    )
    
    # Save suspicious fights for manual review
    if suspicious:
        suspicious_df = pd.DataFrame(suspicious)
        suspicious_df.to_csv('suspicious_odds_2025.csv', index=False)
        logger.info("\n✅ Suspicious fights saved to: suspicious_odds_2025.csv")

