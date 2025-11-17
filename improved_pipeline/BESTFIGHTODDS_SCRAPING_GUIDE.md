# BestFightOdds.com Scraping Guide

## Overview

BestFightOdds.com is a great source for historical UFC betting odds. It's free and has data going back years.

## Site Structure

BestFightOdds organizes data in two main ways:

1. **By Fighter**: `/fighters/{fighter-name-slug}`
   - Shows all fights for a specific fighter
   - Example: `/fighters/merab-dvalishvili`

2. **By Event**: `/events/{event-name-slug}`
   - Shows all fights for a specific event
   - Example: `/events/ufc-300`

## Scraping Strategy

### Option 1: Scrape by Event (Recommended)

**Pros**:
- More efficient (get all fights at once)
- Less requests needed
- Event pages are easier to parse

**Steps**:
1. Find UFC events in 2025
2. Visit each event page
3. Parse all fights from the event
4. Extract odds for each fight

### Option 2: Scrape by Fighter

**Pros**:
- Can verify specific fighters
- Good for fixing suspicious odds

**Cons**:
- More requests (one per fighter)
- Slower

**Steps**:
1. For each missing fight, find fighter page
2. Search for the specific fight
3. Extract odds

## Implementation Notes

### URL Format

- Fighter: `https://www.bestfightodds.com/fighters/{slug}`
- Event: `https://www.bestfightodds.com/events/{slug}`
- Search: `https://www.bestfightodds.com/search?q={query}`

### Odds Format

BestFightOdds shows odds in multiple formats:
- **American**: +150, -200
- **Decimal**: 1.50, 2.00
- **Fractional**: 3/2, 1/2

We need **decimal** format for our data.

### Parsing Challenges

1. **Dynamic Content**: Some content may be loaded via JavaScript
2. **Rate Limiting**: Don't scrape too fast (add delays)
3. **HTML Structure**: May change over time

## Quick Start

1. **Inspect Site Structure**:
   ```bash
   # Visit a fighter page
   https://www.bestfightodds.com/fighters/merab-dvalishvili
   
   # Visit an event page
   https://www.bestfightodds.com/events/ufc-300
   ```

2. **Update Parsing Logic**:
   - Open browser dev tools
   - Inspect HTML structure
   - Update `get_fighter_odds_from_bestfightodds()` function
   - Update `get_ufc_event_odds_from_bestfightodds()` function

3. **Test on Sample Fights**:
   ```python
   # Test single fight
   f1_odds, f2_odds = get_fighter_odds_from_bestfightodds(
       "Merab Dvalishvili", 
       "Cory Sandhagen", 
       "2025-10-04"
   )
   ```

4. **Run Full Scrape**:
   ```bash
   python scrape_bestfightodds_2025.py
   ```

## Rate Limiting

- Add 2-3 second delays between requests
- Don't scrape too aggressively
- Respect robots.txt (if present)

## Converting Odds Formats

```python
def american_to_decimal(american_odds):
    """Convert American odds (+150, -200) to decimal"""
    if american_odds > 0:
        return (american_odds / 100) + 1
    else:
        return (100 / abs(american_odds)) + 1

def fractional_to_decimal(fractional_str):
    """Convert fractional odds (3/2) to decimal"""
    parts = fractional_str.split('/')
    if len(parts) == 2:
        return (int(parts[0]) / int(parts[1])) + 1
    return None
```

## Next Steps

1. **Inspect BestFightOdds HTML structure** for 2025 events
2. **Update parsing functions** based on actual structure
3. **Test on a few fights** before full scrape
4. **Run full scrape** for all 152 missing fights
5. **Verify suspicious odds** (26 fights)

## Alternative: Manual Entry Tool

If scraping is too complex, create a manual entry tool:

```python
def manual_odds_entry_tool():
    """Interactive tool to manually enter odds"""
    df = pd.read_csv('../UFC_full_data_silver.csv')
    missing = df[df['f_1_odds'].isna() | df['f_2_odds'].isna()]
    
    for idx, row in missing.iterrows():
        print(f"\n{row['f_1_name']} vs {row['f_2_name']}")
        print(f"Date: {row['event_date']}")
        f1_odds = input("Fighter 1 odds (decimal): ")
        f2_odds = input("Fighter 2 odds (decimal): ")
        # Update dataframe
```

## Resources

- BestFightOdds: https://www.bestfightodds.com/
- BeautifulSoup docs: https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- Requests docs: https://requests.readthedocs.io/

