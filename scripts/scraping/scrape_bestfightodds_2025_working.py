"""
Working scraper for BestFightOdds.com 2025 UFC odds
Based on actual site structure inspection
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


def american_to_decimal(american_odds_str: str) -> float:
    """
    Convert American odds to decimal format
    Examples: '+150' -> 2.50, '-200' -> 1.50
    """
    if not american_odds_str or american_odds_str == '':
        return None
    
    # Remove arrows and other symbols
    clean_odds = re.sub(r'[▲▼]', '', str(american_odds_str)).strip()
    
    try:
        odds_value = int(clean_odds)
        
        if odds_value > 0:
            # Positive odds: (odds / 100) + 1
            return (odds_value / 100) + 1
        else:
            # Negative odds: (100 / abs(odds)) + 1
            return (100 / abs(odds_value)) + 1
    except (ValueError, TypeError):
        return None


def parse_fight_odds_from_table(fighter1_name: str, fighter2_name: str, soup: BeautifulSoup):
    """
    Parse odds for a specific fight from BestFightOdds page
    
    Structure:
    - Fighter names are in <th> tags with <span class="t-b-fcc"> containing the name
    - Odds are in <td class="but-sg"> tags with <span> tags containing American odds
    
    Returns: (fighter1_odds, fighter2_odds) as decimal, or (None, None)
    """
    # Find all tables with odds
    tables = soup.find_all('table', class_='odds-table')
    
    fighter1_odds_list = []
    fighter2_odds_list = []
    
    # Look through each odds table
    for table in tables:
        rows = table.find_all('tr')
        
        # Skip header row
        for row in rows[1:]:
            # Get fighter name from <th> tag
            th_tag = row.find('th')
            if not th_tag:
                continue
            
            # Get name from span with class "t-b-fcc"
            name_span = th_tag.find('span', class_='t-b-fcc')
            if not name_span:
                continue
            
            fighter_name_in_row = name_span.get_text(strip=True)
            
            # Check if this is one of our fighters
            f1_match = fighter1_name.lower() in fighter_name_in_row.lower()
            f2_match = fighter2_name.lower() in fighter_name_in_row.lower()
            
            if f1_match or f2_match:
                # Found one of our fighters! Now find the opponent in next row
                row_idx = rows.index(row)
                if row_idx + 1 < len(rows):
                    next_row = rows[row_idx + 1]
                    next_th = next_row.find('th')
                    if next_th:
                        next_name_span = next_th.find('span', class_='t-b-fcc')
                        if next_name_span:
                            opponent_name = next_name_span.get_text(strip=True)
                            
                            # Check if opponent matches
                            if f1_match and fighter2_name.lower() in opponent_name.lower():
                                # This is fighter1 vs fighter2
                                # Extract odds for both fighters
                                f1_odds_cells = row.find_all('td', class_='but-sg')
                                f2_odds_cells = next_row.find_all('td', class_='but-sg')
                                
                                # Extract odds from fighter1 row
                                for cell in f1_odds_cells:
                                    odds_span = cell.find('span', id=re.compile(r'oID'))
                                    if odds_span:
                                        odds_str = odds_span.get_text(strip=True)
                                        decimal = american_to_decimal(odds_str)
                                        if decimal:
                                            fighter1_odds_list.append(decimal)
                                
                                # Extract odds from fighter2 row
                                for cell in f2_odds_cells:
                                    odds_span = cell.find('span', id=re.compile(r'oID'))
                                    if odds_span:
                                        odds_str = odds_span.get_text(strip=True)
                                        decimal = american_to_decimal(odds_str)
                                        if decimal:
                                            fighter2_odds_list.append(decimal)
                                
                                break
                            elif f2_match and fighter1_name.lower() in opponent_name.lower():
                                # This is fighter2 vs fighter1 (reversed)
                                # Extract odds for both fighters
                                f2_odds_cells = row.find_all('td', class_='but-sg')
                                f1_odds_cells = next_row.find_all('td', class_='but-sg')
                                
                                # Extract odds from fighter2 row
                                for cell in f2_odds_cells:
                                    odds_span = cell.find('span', id=re.compile(r'oID'))
                                    if odds_span:
                                        odds_str = odds_span.get_text(strip=True)
                                        decimal = american_to_decimal(odds_str)
                                        if decimal:
                                            fighter2_odds_list.append(decimal)
                                
                                # Extract odds from fighter1 row
                                for cell in f1_odds_cells:
                                    odds_span = cell.find('span', id=re.compile(r'oID'))
                                    if odds_span:
                                        odds_str = odds_span.get_text(strip=True)
                                        decimal = american_to_decimal(odds_str)
                                        if decimal:
                                            fighter1_odds_list.append(decimal)
                                
                                break
    
    # Return average odds if we found any
    if fighter1_odds_list and fighter2_odds_list:
        f1_avg = np.mean(fighter1_odds_list)
        f2_avg = np.mean(fighter2_odds_list)
        return f1_avg, f2_avg
    
    return None, None


def get_fight_odds_from_bestfightodds(fighter1_name: str, fighter2_name: str, event_date: str = None):
    """
    Get odds for a specific fight from BestFightOdds
    
    Strategy:
    1. Try fighter1's page
    2. Try fighter2's page
    3. Try event page if date provided
    """
    base_url = "https://www.bestfightodds.com"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    }
    
    def get_fighter_slug(name: str) -> str:
        """Convert fighter name to URL slug"""
        slug = name.lower().strip()
        slug = slug.replace(' ', '-')
        slug = slug.replace("'", '')
        slug = slug.replace('.', '')
        slug = re.sub(r'[^a-z0-9\-]', '', slug)
        return slug
    
    # Try fighter1's page
    fighter1_slug = get_fighter_slug(fighter1_name)
    fighter1_url = f"{base_url}/fighters/{fighter1_slug}"
    
    try:
        response = requests.get(fighter1_url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            f1_odds, f2_odds = parse_fight_odds_from_table(fighter1_name, fighter2_name, soup)
            if f1_odds and f2_odds:
                return f1_odds, f2_odds
    except Exception as e:
        pass
    
    # Try fighter2's page
    time.sleep(1)  # Rate limiting
    fighter2_slug = get_fighter_slug(fighter2_name)
    fighter2_url = f"{base_url}/fighters/{fighter2_slug}"
    
    try:
        response = requests.get(fighter2_url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            f1_odds, f2_odds = parse_fight_odds_from_table(fighter1_name, fighter2_name, soup)
            if f1_odds and f2_odds:
                return f1_odds, f2_odds
    except Exception as e:
        pass
    
    return None, None


def scrape_all_2025_odds_from_bestfightodds(data_path: str = '../UFC_full_data_silver.csv',
                                            output_path: str = '../UFC_full_data_silver_updated_odds.csv',
                                            max_fights: int = None):
    """
    Scrape all missing 2025 odds from BestFightOdds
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
    missing_odds = df_2025[~has_odds].copy().sort_values('event_date')
    
    logger.info("  Total: {total}")
    logger.info("  With odds: {has_odds.sum()} ({has_odds.sum()/total*100:.1f}%)")
    logger.info("  Missing: {len(missing_odds)} ({len(missing_odds)/total*100:.1f}%)")
    
    if max_fights:
        missing_odds = missing_odds.head(max_fights)
        logger.info("  Limiting to first {max_fights} fights for testing")
    else:
        logger.info("  Scraping all {len(missing_odds)} missing fights")
    
    # Scrape missing odds
    logger.info("\n" + "="*80)
    logger.info("SCRAPING MISSING ODDS")
    logger.info("="*80)
    
    fight_updates = {}
    successful = 0
    failed = 0
    
    for idx, (row_idx, row) in enumerate(missing_odds.iterrows(), 1):
        f1_name = row['f_1_name']
        f2_name = row['f_2_name']
        event_date = row['event_date']
        
        logger.info("\n[{idx}/{len(missing_odds)}] {f1_name} vs {f2_name} ({event_date.strftime('%Y-%m-%d')})")
        
        f1_odds, f2_odds = get_fight_odds_from_bestfightodds(f1_name, f2_name, event_date)
        
        if f1_odds and f2_odds:
            fight_updates[(f1_name, f2_name, event_date)] = (f1_odds, f2_odds)
            successful += 1
            logger.info("  ✅ Found: {f1_odds:.2f} vs {f2_odds:.2f}")
        else:
            failed += 1
            logger.info("  ❌ Not found")
        
        # Rate limiting
        time.sleep(2)
    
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
    
    # Summary
    logger.info("\n" + "="*80)
    logger.info("SUMMARY")
    logger.info("="*80)
    logger.info("Total fights processed: {len(missing_odds)}")
    logger.info("Successfully scraped: {successful}")
    logger.info("Failed: {failed}")
    logger.info("Success rate: {successful/len(missing_odds)*100:.1f}%")
    
    return fight_updates


if __name__ == "__main__":
    logger.info("\n⚠️  NOTE: This will scrape BestFightOdds.com")
    logger.info("   - Rate limiting: 2 seconds between requests")
    logger.info("   - Will process all 152 missing fights")
    logger.info("   - Takes ~5-10 minutes")
    logger.info("\nStarting scrape...")
    
    # Scrape all missing fights
    updates = scrape_all_2025_odds_from_bestfightodds()  # Scrape all 152 missing fights
    
    logger.info("\n✅ Scraping complete!")
    logger.info("   Found odds for {len(updates)} fights")

