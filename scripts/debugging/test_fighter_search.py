"""Test if we can find fighters on BestFightOdds"""
import requests
from bs4 import BeautifulSoup
import re

def test_fighter_search(fighter_name):
    """Test if we can find a fighter on BestFightOdds"""
    base_url = "https://www.bestfightodds.com"
    
    # Try different slug formats
    slugs = [
        fighter_name.lower().replace(' ', '-').replace("'", '').replace('.', ''),
        fighter_name.lower().replace(' ', '-'),
        re.sub(r'[^a-z0-9\-]', '', fighter_name.lower().replace(' ', '-')),
    ]
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    for slug in slugs:
        url = f"{base_url}/fighters/{slug}"
        try:
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                title = soup.title.string if soup.title else ''
                if '404' not in title.lower() and 'not found' not in title.lower():
                    print(f"✅ Found: {fighter_name} -> {url}")
                    return url
        except (requests.RequestException, requests.Timeout, requests.ConnectionError, AttributeError):
            pass
    
    # Try search
    search_url = f"{base_url}/search"
    params = {'q': fighter_name}
    try:
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            links = soup.find_all('a', href=re.compile(r'/fighters/'))
            for link in links[:5]:
                link_text = link.get_text(strip=True)
                if fighter_name.lower() in link_text.lower():
                    fighter_url = f"{base_url}{link['href']}"
                    print(f"✅ Found via search: {fighter_name} -> {fighter_url}")
                    return fighter_url
    except (requests.RequestException, requests.Timeout, requests.ConnectionError, KeyError, AttributeError):
        pass
    
    print(f"❌ Not found: {fighter_name}")
    return None

# Test the missing fighters
test_fighters = [
    'Thiago Moises',
    'Trey Ogden', 
    'Cesar Almeida',
    'Abdul Razak Alhassan',
    'Chris Curtis',
    'Roman Kopylov'
]

print("Testing fighter searches...")
for fighter in test_fighters:
    test_fighter_search(fighter)

