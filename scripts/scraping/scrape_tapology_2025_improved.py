"""
Improved Tapology scraper for 2025 UFC odds
Tapology.com is MMA-focused and accessible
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
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def get_fighter_tapology_url(fighter_name: str):
    """
    Get Tapology fighter page URL
    Tapology uses: /fighters/{slug}
    """
    base_url = "https://www.tapology.com"
    
    # Convert name to slug
    slug = fighter_name.lower().strip()
    slug = slug.replace(' ', '-')
    slug = slug.replace("'", '')
    slug = slug.replace('.', '')
    slug = re.sub(r'[^a-z0-9\-]', '', slug)
    
    return f"{base_url}/fighters/{slug}"


def search_fight_on_tapology(fighter1_name: str, fighter2_name: str, event_date: str):
    """
    Search for a fight on Tapology and extract odds
    """
    base_url = "https://www.tapology.com"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    # Try fighter1's page
    fighter1_url = get_fighter_tapology_url(fighter1_name)
    
    try:
        response = requests.get(fighter1_url, headers=headers, timeout=10, verify=False)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for fight cards/schedule
            # Tapology structure: fights are listed in various formats
            # Need to find the specific fight
            
            # Look for opponent name in page
            page_text = soup.get_text()
            if fighter2_name.lower() in page_text.lower():
                # Found opponent, now look for odds
                # Tapology may show odds in different formats
                
                # Look for betting odds sections
                # Common patterns: "odds", "betting", "moneyline", etc.
                odds_sections = soup.find_all(['div', 'span', 'td'], class_=re.compile(r'odds|betting|moneyline', re.I))
                
                # Also check for text patterns
                # Look for decimal odds near fighter names
                decimal_pattern = r'\d\.\d{2}'
                american_pattern = r'[+-]\d{3,4}'
                
                # Try to find odds near fighter names
                # This is a simplified approach - may need refinement
                
                # For now, return None - need to inspect actual Tapology structure
                logger.info("  Found {fighter2_name} on {fighter1_name}'s page, but need to parse odds structure")
                return None, None
        
        # Try search
        search_url = f"{base_url}/search"
        params = {'q': f"{fighter1_name} {fighter2_name}"}
        
        response = requests.get(search_url, params=params, headers=headers, timeout=10, verify=False)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for fight links
            fight_links = soup.find_all('a', href=re.compile(r'/fightcenter/|/fights/'))
            
            for link in fight_links[:5]:
                link_text = link.get_text(strip=True)
                if fighter1_name.lower() in link_text.lower() and fighter2_name.lower() in link_text.lower():
                    fight_url = f"{base_url}{link['href']}"
                    logger.info("  Found fight page: {fight_url}")
                    
                    # Get fight page
                    fight_response = requests.get(fight_url, headers=headers, timeout=10, verify=False)
                    if fight_response.status_code == 200:
                        fight_soup = BeautifulSoup(fight_response.content, 'html.parser')
                        
                        # Look for odds on fight page
                        # Tapology may display odds in various formats
                        page_text = fight_soup.get_text()
                        
                        # Look for odds patterns
                        # Would need to inspect actual page structure
                        logger.info("  Fight page found, need to parse odds structure")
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
    
    # Test on a few fights first
    logger.info("\nTesting on first 10 fights...")
    fight_updates = {}
    
    for idx, (row_idx, row) in enumerate(missing_odds.head(10).iterrows(), 1):
        f1_name = row['f_1_name']
        f2_name = row['f_2_name']
        event_date = row['event_date']
        
        logger.info("\n[{idx}/10] {f1_name} vs {f2_name}")
        f1_odds, f2_odds = search_fight_on_tapology(f1_name, f2_name, event_date)
        
        if f1_odds and f2_odds:
            fight_updates[(f1_name, f2_name, event_date)] = (f1_odds, f2_odds)
            logger.info("  ✅ Found: {f1_odds:.2f} vs {f2_odds:.2f}")
        else:
            logger.info("  ❌ Not found or parsing needs work")
        
        time.sleep(2)
    
    logger.info("\n✅ Test complete!")
    logger.info("   Found odds for {len(fight_updates)} fights")
    logger.info("\nNext: Inspect Tapology HTML structure to improve parsing")


if __name__ == "__main__":
    scrape_tapology_2025()

