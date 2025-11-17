"""
Scrape 2025 odds by event instead of by fighter
Event pages are more reliable for finding all fights at once
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import requests
from bs4 import BeautifulSoup
import time
import re
from datetime import datetime
from scrape_bestfightodds_2025_working import american_to_decimal, parse_fight_odds_from_table


def find_ufc_event_on_bestfightodds(event_date, event_name=None):
    """
    Find UFC event page on BestFightOdds by date
    
    Returns: event URL or None
    """
    base_url = "https://www.bestfightodds.com"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    # Try archive page - events are often listed there
    archive_url = f"{base_url}/archive"
    
    try:
        response = requests.get(archive_url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for event links with the date
            date_str = event_date.strftime('%Y-%m-%d')
            date_str_alt = event_date.strftime('%b %d, %Y')
            
            # Find all event links
            event_links = soup.find_all('a', href=re.compile(r'/events/'))
            
            for link in event_links:
                link_text = link.get_text(strip=True)
                # Check if date matches
                if date_str in link_text or date_str_alt in link_text:
                    event_url = f"{base_url}{link['href']}"
                    return event_url
    except Exception as e:
        logger.info("Error searching archive: {e}")
    
    return None


def scrape_event_fights(event_url):
    """
    Scrape all fights from an event page
    
    Returns: dict of {(f1_name, f2_name): (f1_odds, f2_odds)}
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    fights_odds = {}
    
    try:
        response = requests.get(event_url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all odds tables
            tables = soup.find_all('table', class_='odds-table')
            
            for table in tables:
                rows = table.find_all('tr')
                
                # Look for pairs of fighters (they're in consecutive rows)
                for i in range(1, len(rows) - 1):
                    row1 = rows[i]
                    row2 = rows[i + 1]
                    
                    th1 = row1.find('th')
                    th2 = row2.find('th')
                    
                    if th1 and th2:
                        name_span1 = th1.find('span', class_='t-b-fcc')
                        name_span2 = th2.find('span', class_='t-b-fcc')
                        
                        if name_span1 and name_span2:
                            f1_name = name_span1.get_text(strip=True)
                            f2_name = name_span2.get_text(strip=True)
                            
                            # Skip prop bets
                            if 'rounds' in f1_name.lower() or 'rounds' in f2_name.lower():
                                continue
                            
                            # Extract odds
                            f1_odds_cells = row1.find_all('td', class_='but-sg')
                            f2_odds_cells = row2.find_all('td', class_='but-sg')
                            
                            f1_odds_list = []
                            f2_odds_list = []
                            
                            for cell in f1_odds_cells:
                                odds_span = cell.find('span', id=re.compile(r'oID'))
                                if odds_span:
                                    odds_str = odds_span.get_text(strip=True)
                                    decimal = american_to_decimal(odds_str)
                                    if decimal:
                                        f1_odds_list.append(decimal)
                            
                            for cell in f2_odds_cells:
                                odds_span = cell.find('span', id=re.compile(r'oID'))
                                if odds_span:
                                    odds_str = odds_span.get_text(strip=True)
                                    decimal = american_to_decimal(odds_str)
                                    if decimal:
                                        f2_odds_list.append(decimal)
                            
                            if f1_odds_list and f2_odds_list:
                                f1_avg = sum(f1_odds_list) / len(f1_odds_list)
                                f2_avg = sum(f2_odds_list) / len(f2_odds_list)
                                fights_odds[(f1_name, f2_name)] = (f1_avg, f2_avg)
            
    except Exception as e:
        logger.info("Error scraping event: {e}")
    
    return fights_odds


def scrape_2025_by_event():
    """
    Scrape 2025 odds by grouping fights by event
    More efficient than scraping fighter by fighter
    """
    logger.info("="*80)
    logger.info("SCRAPING 2025 ODDS BY EVENT")
    logger.info("="*80)
    
    # Load data
    df = pd.read_csv('../UFC_full_data_silver.csv')
    df['event_date'] = pd.to_datetime(df['event_date'])
    
    # Get 2025 fights
    df_2025 = df[df['event_date'].dt.year == 2025].copy()
    missing_odds = df_2025[df_2025['f_1_odds'].isna() | df_2025['f_2_odds'].isna()].copy()
    
    logger.info("\nMissing odds: {len(missing_odds)} fights")
    
    # Group by event date
    events = missing_odds.groupby('event_date')
    
    logger.info("\nUnique event dates: {len(events)}")
    
    fight_updates = {}
    events_processed = 0
    events_found = 0
    
    for event_date, event_fights in events:
        events_processed += 1
        logger.info("\n[{events_processed}/{len(events)}] Event: {event_date.strftime('%Y-%m-%d')} ({len(event_fights)} fights)")
        
        # Try to find event page
        event_url = find_ufc_event_on_bestfightodds(event_date)
        
        if event_url:
            logger.info("  ✅ Found event page: {event_url}")
            events_found += 1
            
            # Scrape all fights from event
            event_fights_odds = scrape_event_fights(event_url)
            logger.info("  Found {len(event_fights_odds)} fights with odds")
            
            # Match to our data
            for idx, row in event_fights.iterrows():
                f1_name = row['f_1_name']
                f2_name = row['f_2_name']
                
                # Try to match (handle name variations)
                matched = False
                for (bf_f1, bf_f2), (f1_odds, f2_odds) in event_fights_odds.items():
                    # Check if names match (fuzzy matching)
                    if (f1_name.lower() in bf_f1.lower() and f2_name.lower() in bf_f2.lower()) or \
                       (f1_name.lower() in bf_f2.lower() and f2_name.lower() in bf_f1.lower()):
                        fight_updates[(f1_name, f2_name, event_date)] = (f1_odds, f2_odds)
                        logger.info("    ✅ Matched: {f1_name} vs {f2_name} -> {f1_odds:.2f} vs {f2_odds:.2f}")
                        matched = True
                        break
                
                if not matched:
                    logger.info("    ❌ No match: {f1_name} vs {f2_name}")
        else:
            logger.info("  ❌ Event page not found")
        
        time.sleep(2)  # Rate limiting
    
    logger.info("\n{'='*80}")
    logger.info("SUMMARY")
    logger.info("{'='*80}")
    logger.info("Events processed: {events_processed}")
    logger.info("Events found: {events_found}")
    logger.info("Fights matched: {len(fight_updates)}")
    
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
    updates = scrape_2025_by_event()

