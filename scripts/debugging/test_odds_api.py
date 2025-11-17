"""Test The Odds API to see what it returns"""
import requests
import json

api_key = '8a11abc2afa305aa82a553df38d1f2d5'
url = 'https://api.the-odds-api.com/v4/sports/mma_mixed_martial_arts/odds'
params = {
    'apiKey': api_key,
    'regions': 'us',
    'markets': 'h2h',
    'oddsFormat': 'decimal'
}

r = requests.get(url, params=params)
print(f'Status: {r.status_code}')
data = r.json()
print(f'Events returned: {len(data)}')

if data:
    print('\nFirst event:')
    print(json.dumps(data[0], indent=2)[:1000])
else:
    print('\nNo events found')
    print('Response:', r.text[:500])

