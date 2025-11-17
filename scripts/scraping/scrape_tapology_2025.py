"""
Scrape 2025 UFC odds from Tapology.com
Tapology is accessible and MMA-focused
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


def search_fight_on_tapology(fighter1_name: str, fighter2_name: str, event_date: str):
    """
    Search for a fight on Tapology
    """
    base_url = "https://www.tapology.com"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    # Tapology search
    search_url = f"{base_url}/search"
    params = {'q': f"{fighter1_name} {fighter2_name}"}
    
    try:
        response = requests.get(search_url, params=params, headers=headers, timeout=10, verify=False)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for fight links
            fight_links = soup.find_all('a', href=re.compile(r'/fightcenter/'))
            
            for link in fight_links[:5]:  # Check first 5 results
                link_text = link.get_text(strip=True)
                # Check if both fighters are in the link text
                if fighter1_name.lower() in link_text.lower() and fighter2_name.lower() in link_text.lower():
                    fight_url = f"{base_url}{link['href']}"
                    logger.info("  Found fight page: {fight_url}")
                    
                    # Get fight page
                    fight_response = requests.get(fight_url, headers=headers, timeout=10, verify=False)
                    if fight_response.status_code == 200:
                        fight_soup = BeautifulSoup(fight_response.content, 'html.parser')
                        
                        # Look for odds on fight page
                        # Tapology structure may vary - need to inspect
                        # Common patterns: betting odds, moneylines, etc.
                        
                        # Try to find odds in various formats
                        page_text = fight_soup.get_text()
                        
                        # Look for American odds patterns
                        american_odds = re.findall(r'[+-]\d{3,4}', page_text)
                        if american_odds:
                            logger.info("  Found odds patterns: {american_odds[:5]}")
                            # Would need to match to fighters
                        
                        # Look for decimal odds
                        decimal_odds = re.findall(r'\d\.\d{2}', page_text)
                        if decimal_odds:
                            logger.info("  Found decimal patterns: {decimal_odds[:5]}")
                        
                        # For now, return None - need to inspect Tapology structure
                        return None, None
    except Exception as e:
        logger.info("  Error: {e}")
    
    return None, None


def scrape_tapology_2025():
    """
    Scrape 2025 odds from Tapology
    """
    logger.info("="*80)
    logger.info("SCRAPING 2025 ODDS FROM TAPOLOGY.COM")
    logger.info("="*80)
    
    # Load data
    df = pd.read_csv('../UFC_full_data_silver.csv')
    df['event_date'] = pd.to_datetime(df['event_date'])
    
    # Get 2025 missing odds
    df_2025 = df[df['event_date'].dt.year == 2025].copy()
    missing_odds = df_2025[df_2025['f_1_odds'].isna() | df_2025['f_2_odds'].isna()].copy()
    
    logger.info("\nMissing odds: {len(missing_odds)} fights")
    logger.info("\n⚠️  NOTE: Tapology scraper needs structure inspection")
    logger.info("   Visit a Tapology fight page to see how odds are displayed")
    logger.info("   Then update parsing logic")
    
    # Test on a few fights
    logger.info("\nTesting on first 5 fights...")
    for idx, (row_idx, row) in enumerate(missing_odds.head(5).iterrows(), 1):
        f1_name = row['f_1_name']
        f2_name = row['f_2_name']
        event_date = row['event_date']
        
        logger.info("\n[{idx}/5] {f1_name} vs {f2_name}")
        f1_odds, f2_odds = search_fight_on_tapology(f1_name, f2_name, event_date)
        
        if f1_odds and f2_odds:
            logger.info("  ✅ Found: {f1_odds:.2f} vs {f2_odds:.2f}")
        else:
            logger.info("  ❌ Not found or parsing needs work")
        
        time.sleep(2)


if __name__ == "__main__":
    # Disable SSL warnings for testing
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    scrape_tapology_2025()

