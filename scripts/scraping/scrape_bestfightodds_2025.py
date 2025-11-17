"""
Scrape 2025 UFC betting odds from BestFightOdds.com
BestFightOdds has historical odds data and is free to scrape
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
from urllib.parse import quote, urljoin


def get_fighter_url_slug(fighter_name: str):
    """
    Convert fighter name to BestFightOdds URL slug format
    Example: "Merab Dvalishvili" -> "merab-dvalishvili"
    """
    # Clean name: lowercase, replace spaces with hyphens, remove special chars
    slug = fighter_name.lower().strip()
    slug = slug.replace(' ', '-')
    slug = slug.replace("'", '')
    slug = slug.replace('.', '')
    slug = re.sub(r'[^a-z0-9\-]', '', slug)
    return slug


def search_fighter_on_bestfightodds(fighter_name: str):
    """
    Search for a fighter on BestFightOdds and get their page URL
    """
    base_url = "https://www.bestfightodds.com"
    search_url = f"{base_url}/search"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
    }
    
    try:
        # Try direct fighter page first
        fighter_slug = get_fighter_url_slug(fighter_name)
        fighter_url = f"{base_url}/fighters/{fighter_slug}"
        
        response = requests.get(fighter_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            # Check if page exists (not 404)
            if soup.find('h1') and fighter_name.lower() in soup.find('h1').get_text().lower():
                return fighter_url
        
        # If direct page doesn't work, try search
        params = {'q': fighter_name}
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            # Find fighter links in search results
            links = soup.find_all('a', href=re.compile(r'/fighters/'))
            for link in links:
                if fighter_name.lower() in link.get_text().lower():
                    return urljoin(base_url, link['href'])
    
    except Exception as e:
        logger.info("Error searching for {fighter_name}: {e}")
    
    return None


def get_fighter_odds_from_bestfightodds(fighter_name: str, opponent_name: str, event_date: str):
    """
    Get odds for a specific fight from BestFightOdds
    
    Returns: (fighter_odds, opponent_odds) or (None, None) if not found
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
    }
    
    try:
        # Try to find fighter page
        fighter_url = search_fighter_on_bestfightodds(fighter_name)
        
        if not fighter_url:
            logger.info("  Could not find page for {fighter_name}")
            return None, None
        
        logger.info("  Found page: {fighter_url}")
        
        response = requests.get(fighter_url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            logger.info("  Error: Status code {response.status_code}")
            return None, None
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # BestFightOdds structure: fights are in tables
        # Look for fight tables with opponent name and date
        fight_tables = soup.find_all('table', class_=re.compile(r'fight|odds|match'))
        
        # Also check for divs with fight data
        fight_divs = soup.find_all('div', class_=re.compile(r'fight|match|event'))
        
        # Search for the specific fight
        target_date = pd.to_datetime(event_date).strftime('%Y-%m-%d')
        target_date_alt = pd.to_datetime(event_date).strftime('%m/%d/%Y')
        
        # Look through page content for the fight
        page_text = soup.get_text()
        
        # Check if opponent name appears on page
        if opponent_name.lower() not in page_text.lower():
            logger.info("  Opponent {opponent_name} not found on {fighter_name}'s page")
            return None, None
        
        # Try to find odds in various formats
        # BestFightOdds typically shows odds as: +150, -200, or 1.50, 2.00
        
        # Look for odds near opponent name
        # This is a simplified parser - may need adjustment based on actual site structure
        
        # Try to find the fight row/entry
        # Common patterns: fighter name, opponent name, odds, date
        
        # For now, return None - need to inspect actual page structure
        logger.info("  Found fight page but need to parse odds structure")
        logger.info("  TODO: Inspect page HTML to extract odds")
        
        return None, None
        
    except Exception as e:
        logger.info("  Error getting odds: {e}")
        return None, None


def get_ufc_event_odds_from_bestfightodds(event_date: str):
    """
    Get all odds for a UFC event on a specific date from BestFightOdds
    
    BestFightOdds organizes by events, so this might be more reliable
    """
    base_url = "https://www.bestfightodds.com"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    }
    
    try:
        # BestFightOdds events page
        events_url = f"{base_url}/events"
        
        response = requests.get(events_url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            return {}
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find event matching the date
        target_date = pd.to_datetime(event_date)
        date_str = target_date.strftime('%Y-%m-%d')
        
        # Look for event links with the date
        event_links = soup.find_all('a', href=re.compile(r'/events/'))
        
        fights_odds = {}
        
        for link in event_links:
            link_text = link.get_text()
            # Check if date matches
            if date_str in link_text or target_date.strftime('%b %d, %Y') in link_text:
                event_url = urljoin(base_url, link['href'])
                logger.info("  Found event: {link_text} -> {event_url}")
                
                # Get event page
                event_response = requests.get(event_url, headers=headers, timeout=10)
                if event_response.status_code == 200:
                    event_soup = BeautifulSoup(event_response.content, 'html.parser')
                    
                    # Parse fights from event page
                    # This would need to be customized based on BestFightOdds structure
                    # fights_odds = parse_event_fights(event_soup)
        
        return fights_odds
        
    except Exception as e:
        logger.info("Error getting event odds: {e}")
        return {}


def scrape_all_2025_odds_from_bestfightodds(data_path: str = '../UFC_full_data_silver.csv',
                                            output_path: str = '../UFC_full_data_silver_updated_odds.csv'):
    """
    Main function to scrape 2025 odds from BestFightOdds
    """
    logger.info("="*80)
    logger.info("SCRAPING 2025 UFC ODDS FROM BESTFIGHTODDS.COM")
    logger.info("="*80)
    
    # Load data
    logger.info("\nLoading data...")
    df = pd.read_csv(data_path)
    df['event_date'] = pd.to_datetime(df['event_date'])
    
    # Get 2025 fights
    df_2025 = df[df['event_date'].dt.year == 2025].copy()
    
    logger.info("\n2025 Fights:")
    total = len(df_2025)
    has_odds = df_2025['f_1_odds'].notna() & df_2025['f_2_odds'].notna()
    missing_odds = df_2025[~has_odds].copy()
    
    logger.info("  Total: {total}")
    logger.info("  With odds: {has_odds.sum()} ({has_odds.sum()/total*100:.1f}%)")
    logger.info("  Missing: {len(missing_odds)} ({len(missing_odds)/total*100:.1f}%)")
    
    # Group by event date for efficiency
    logger.info("\n" + "="*80)
    logger.info("SCRAPING MISSING ODDS BY EVENT")
    logger.info("="*80)
    
    fight_updates = {}
    events_scraped = set()
    
    for idx, row in missing_odds.iterrows():
        event_date = row['event_date']
        f1_name = row['f_1_name']
        f2_name = row['f_2_name']
        
        # Skip if we already scraped this event
        if event_date in events_scraped:
            continue
        
        logger.info("\nScraping event: {event_date.strftime('%Y-%m-%d')}")
        logger.info("  Fight: {f1_name} vs {f2_name}")
        
        # Try to get all fights from this event at once
        event_fights = get_ufc_event_odds_from_bestfightodds(event_date)
        
        if event_fights:
            events_scraped.add(event_date)
            # Update all fights from this event
            for (f1, f2), (odds1, odds2) in event_fights.items():
                fight_updates[(f1, f2, event_date)] = (odds1, odds2)
        else:
            # Fallback: try individual fighter pages
            logger.info("  Event scraping failed, trying individual fighters...")
            f1_odds, f2_odds = get_fighter_odds_from_bestfightodds(f1_name, f2_name, event_date)
            
            if f1_odds and f2_odds:
                fight_updates[(f1_name, f2_name, event_date)] = (f1_odds, f2_odds)
                logger.info("  ✅ Found: {f1_odds:.2f} vs {f2_odds:.2f}")
            else:
                logger.info("  ❌ Could not find odds")
        
        # Rate limiting
        time.sleep(2)
    
    # Also check suspicious fights
    logger.info("\n" + "="*80)
    logger.info("VERIFYING SUSPICIOUS ODDS")
    logger.info("="*80)
    
    df_2025_with_odds = df_2025[has_odds].copy()
    df_2025_with_odds['f_1_odds_num'] = pd.to_numeric(df_2025_with_odds['f_1_odds'], errors='coerce')
    df_2025_with_odds['f_2_odds_num'] = pd.to_numeric(df_2025_with_odds['f_2_odds'], errors='coerce')
    
    # Load suspicious fights
    try:
        suspicious_df = pd.read_csv('suspicious_odds_2025.csv')
        
        for idx, row in suspicious_df.iterrows():
            event_date = pd.to_datetime(row['date'])
            f1_name = row['f1']
            f2_name = row['f2']
            
            logger.info("\nVerifying: {f1_name} vs {f2_name} ({event_date.strftime('%Y-%m-%d')})")
            logger.info("  Current odds: {row['f1_odds']:.2f} vs {row['f_2_odds']:.2f}")
            
            f1_odds, f2_odds = get_fighter_odds_from_bestfightodds(f1_name, f2_name, event_date)
            
            if f1_odds and f2_odds:
                logger.info("  ✅ BestFightOdds odds: {f1_odds:.2f} vs {f2_odds:.2f}")
                
                # Check if different
                if abs(f1_odds - row['f1_odds']) > 0.5 or abs(f2_odds - row['f_2_odds']) > 0.5:
                    logger.info("  ⚠️  Odds differ significantly - updating!")
                    fight_updates[(f1_name, f2_name, event_date)] = (f1_odds, f2_odds)
                else:
                    logger.info("  ✅ Odds match (or very close)")
            
            time.sleep(2)
    except FileNotFoundError:
        logger.info("  No suspicious_odds_2025.csv file found")
    
    # Update dataframe
    if fight_updates:
        logger.info(f"\n" + "="*80)
        logger.info("UPDATING {len(fight_updates)} FIGHTS")
        logger.info("="*80)
        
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
        
        # Save
        df_updated.to_csv(output_path, index=False)
        logger.info("\n✅ Updated data saved to: {output_path}")
    else:
        logger.info("\n⚠️  No odds updates found")
    
    return fight_updates


if __name__ == "__main__":
    logger.info("\n⚠️  NOTE: This script needs to be customized based on BestFightOdds.com structure")
    logger.info("   Steps:")
    logger.info("   1. Visit BestFightOdds.com and inspect HTML structure")
    logger.info("   2. Update parsing logic in get_fighter_odds_from_bestfightodds()")
    logger.info("   3. Update get_ufc_event_odds_from_bestfightodds() for event pages")
    logger.info("   4. Test on a few fights first")
    logger.info("\nStarting scrape...")
    
    updates = scrape_all_2025_odds_from_bestfightodds()
    
    logger.info("\n✅ Scraping complete!")
    logger.info("   Found odds for {len(updates)} fights")

