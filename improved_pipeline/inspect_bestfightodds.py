"""
Inspect BestFightOdds.com HTML structure to understand how to parse odds
"""

import requests
from utils.logger import get_logger
logger = get_logger(__name__)
from bs4 import BeautifulSoup
import pandas as pd


def inspect_fighter_page(fighter_name: str, slug: str = None):
    """Inspect a fighter's page on BestFightOdds"""
    base_url = "https://www.bestfightodds.com"
    
    if slug:
        url = f"{base_url}/fighters/{slug}"
    else:
        # Try to construct slug
        slug = fighter_name.lower().replace(' ', '-').replace("'", '')
        url = f"{base_url}/fighters/{slug}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    }
    
    logger.info("\n{'='*80}")
    logger.info("Inspecting: {url}")
    logger.info("{'='*80}")
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        logger.info("Status Code: {response.status_code}")
        
        if response.status_code != 200:
            logger.info("Error: Could not access page")
            return None
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        logger.info("\nPage Title: {soup.title.string if soup.title else 'None'}")
        
        # Find all tables
        tables = soup.find_all('table')
        logger.info("\nFound {len(tables)} tables")
        
        for i, table in enumerate(tables):
            logger.info("\n--- Table {i+1} ---")
            logger.info("Classes: {table.get('class', [])}")
            logger.info("ID: {table.get('id', 'None')}")
            
            # Get table headers
            headers_row = table.find('thead')
            if headers_row:
                headers_text = [th.get_text(strip=True) for th in headers_row.find_all(['th', 'td'])]
                logger.info("Headers: {headers_text}")
            
            # Get first few rows
            rows = table.find_all('tr')[:5]
            logger.info("\nFirst {len(rows)} rows:")
            for j, row in enumerate(rows):
                cells = [td.get_text(strip=True) for td in row.find_all(['td', 'th'])]
                logger.info("  Row {j+1}: {cells}")
        
        # Look for specific patterns
        logger.info("\n{'='*80}")
        logger.info("Looking for odds patterns...")
        logger.info("{'='*80}")
        
        # Look for text that looks like odds
        page_text = soup.get_text()
        import re
        
        # American odds pattern: +150, -200
        american_odds = re.findall(r'[+-]\d{3,4}', page_text)
        if american_odds:
            logger.info("\nFound American odds: {american_odds[:10]}")
        
        # Decimal odds pattern: 1.50, 2.00
        decimal_odds = re.findall(r'\d\.\d{2}', page_text)
        if decimal_odds:
            logger.info("\nFound decimal odds: {decimal_odds[:10]}")
        
        # Look for fight dates
        dates = re.findall(r'\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}', page_text)
        if dates:
            logger.info("\nFound dates: {dates[:5]}")
        
        # Save HTML for inspection
        with open('bestfightodds_sample.html', 'w', encoding='utf-8') as f:
            f.write(soup.prettify())
        logger.info("\n✅ Saved HTML to: bestfightodds_sample.html")
        
        return soup
        
    except Exception as e:
        logger.info("Error: {e}")
        return None


def inspect_event_page(event_slug: str):
    """Inspect an event page"""
    base_url = "https://www.bestfightodds.com"
    url = f"{base_url}/events/{event_slug}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    logger.info("\n{'='*80}")
    logger.info("Inspecting Event: {url}")
    logger.info("{'='*80}")
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        logger.info("Status Code: {response.status_code}")
        
        if response.status_code != 200:
            logger.info("Error: Could not access page")
            return None
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        logger.info("\nPage Title: {soup.title.string if soup.title else 'None'}")
        
        # Find tables
        tables = soup.find_all('table')
        logger.info("\nFound {len(tables)} tables")
        
        for i, table in enumerate(tables):
            logger.info("\n--- Table {i+1} ---")
            headers_row = table.find('thead')
            if headers_row:
                headers_text = [th.get_text(strip=True) for th in headers_row.find_all(['th', 'td'])]
                logger.info("Headers: {headers_text}")
            
            rows = table.find_all('tr')[:3]
            for j, row in enumerate(rows):
                cells = [td.get_text(strip=True) for td in row.find_all(['td', 'th'])]
                logger.info("  Row {j+1}: {cells}")
        
        return soup
        
    except Exception as e:
        logger.info("Error: {e}")
        return None


if __name__ == "__main__":
    logger.info("="*80)
    logger.info("INSPECTING BESTFIGHTODDS.COM STRUCTURE")
    logger.info("="*80)
    
    # Test Merab's page (we know he has a fight in 2025)
    logger.info("\n1. Testing Fighter Page:")
    inspect_fighter_page("Merab Dvalishvili", "merab-dvalishvili")
    
    # Test an event page (try to find a 2025 event)
    logger.info("\n\n2. Testing Event Page:")
    # Common UFC event slug format
    inspect_event_page("ufc-300")  # Example event
    
    logger.info("\n" + "="*80)
    logger.info("INSPECTION COMPLETE")
    logger.info("="*80)
    logger.info("\nNext steps:")
    logger.info("1. Review bestfightodds_sample.html")
    logger.info("2. Identify the HTML structure for odds")
    logger.info("3. Update scrape_bestfightodds_2025.py with parsing logic")

