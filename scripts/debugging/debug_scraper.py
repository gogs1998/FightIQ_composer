"""Debug the scraper to see why fights aren't being found"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import requests
from bs4 import BeautifulSoup
from scrape_bestfightodds_2025_working import parse_fight_odds_from_table, american_to_decimal
import re

def debug_fight(f1_name, f2_name):
    """Debug why a specific fight isn't being found"""
    base_url = "https://www.bestfightodds.com"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    
    # Get fighter1 page
    slug1 = f1_name.lower().replace(' ', '-').replace("'", '').replace('.', '')
    url1 = f"{base_url}/fighters/{slug1}"
    
    logger.info("\n{'='*80}")
    logger.info("Debugging: {f1_name} vs {f2_name}")
    logger.info("{'='*80}")
    logger.info("\nFighter 1 URL: {url1}")
    
    try:
        r = requests.get(url1, headers=headers, timeout=10)
        if r.status_code == 200:
            soup = BeautifulSoup(r.content, 'html.parser')
            
            # Find all fighter names on the page
            tables = soup.find_all('table', class_='odds-table')
            logger.info("\nFound {len(tables)} odds tables")
            
            # Check first table
            if tables:
                rows = tables[0].find_all('tr')
                logger.info("\nFirst table has {len(rows)} rows")
                logger.info("\nFighter names found on page:")
                fighters_found = []
                for i, row in enumerate(rows[1:11]):  # First 10 rows
                    th = row.find('th')
                    if th:
                        name_span = th.find('span', class_='t-b-fcc')
                        if name_span:
                            name = name_span.get_text(strip=True)
                            fighters_found.append(name)
                            logger.info("  {i+1}. {name}")
                
                # Check if our fighters are there
                f1_found = any(f1_name.lower() in f.lower() for f in fighters_found)
                f2_found = any(f2_name.lower() in f.lower() for f in fighters_found)
                
                logger.info("\n{f1_name} found: {f1_found}")
                logger.info("{f2_name} found: {f2_found}")
                
                # Try parsing
                f1_odds, f2_odds = parse_fight_odds_from_table(f1_name, f2_name, soup)
                logger.info("\nParse result: {f1_odds} vs {f2_odds}")
                
                if not f1_odds or not f2_odds:
                    logger.info("\n⚠️  Fight not found on page - might be:")
                    logger.info("  1. Future fight (not on site yet)")
                    logger.info("  2. Fight happened but odds removed")
                    logger.info("  3. Name mismatch")
        else:
            logger.info("Error: Status {r.status_code}")
    except Exception as e:
        logger.info("Error: {e}")

# Test the first missing fight
df = pd.read_csv('../UFC_full_data_silver.csv')
df['event_date'] = pd.to_datetime(df['event_date'])
df_2025 = df[df['event_date'].dt.year == 2025]
missing = df_2025[df_2025['f_1_odds'].isna() | df_2025['f_2_odds'].isna()]

if len(missing) > 0:
    first = missing.iloc[0]
    debug_fight(first['f_1_name'], first['f_2_name'])

