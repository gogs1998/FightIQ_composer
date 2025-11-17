# Guide: Scraping 2025 UFC Betting Odds

## Problem

2025 odds data has issues:
- **38% missing** (152 out of 401 fights)
- **Some incorrect odds** (e.g., Merab listed as underdog when he should be favorite)
- **Affecting ROI analysis** - can't trust the numbers

## Current Status

- Total 2025 fights: **401**
- Fights with odds: **249** (62%)
- Missing odds: **152** (38%)
- Suspicious odds: **~10-20 fights** (need verification)

## Solutions

### Option 1: The Odds API (Recommended - Most Reliable)

**Pros**: 
- Very reliable and accurate
- Historical odds available
- Easy to use

**Cons**:
- Paid service (~$10/month for basic plan)
- Requires API key

**Steps**:
1. Sign up at https://the-odds-api.com/
2. Get API key
3. Use the `scrape_2025_odds.py` script with API enabled
4. Update the CSV file

### Option 2: Manual Verification & Entry

**Pros**:
- Free
- Most accurate (you verify each one)
- Good for fixing specific issues

**Cons**:
- Time consuming
- Need to find odds sources manually

**Steps**:
1. Check each fight on BestFightOdds.com or ESPN
2. Verify suspicious fights (like Merab)
3. Update CSV manually or use script

### Option 3: Web Scraping (Not Recommended)

**Pros**:
- Free

**Cons**:
- May violate terms of service
- Sites change structure frequently
- Rate limiting issues
- Less reliable

## Implementation

### Quick Fix: Verify Suspicious Fights

1. **Merab vs Cory Sandhagen** (2025-10-04)
   - Current: Merab 4.06, Cory 1.24
   - Should verify: Was Merab really the underdog?

2. **Other suspicious fights** (check `suspicious_odds_2025.csv`)

### Full Fix: Scrape All Missing Odds

Run the scraping script:
```bash
python scrape_2025_odds.py
```

Or use the API:
```python
from scrape_2025_odds import scrape_all_2025_odds

df, updates, suspicious = scrape_all_2025_odds(
    use_api=True,
    api_key='YOUR_API_KEY_HERE'
)
```

## Data Sources

1. **The Odds API** - https://the-odds-api.com/ (Paid, most reliable)
2. **BestFightOdds.com** - Free but need to scrape
3. **ESPN** - Sometimes has odds
4. **UFCStats.com** - Historical data
5. **Betting sites** - DraftKings, FanDuel, etc. (may have ToS restrictions)

## Next Steps

1. **Immediate**: Verify Merab fight odds manually
2. **Short-term**: Get API key and scrape missing odds
3. **Long-term**: Set up automated odds collection for future fights

## Impact on ROI Analysis

With corrected odds:
- **More accurate ROI calculations**
- **Better strategy comparisons**
- **Trustworthy backtest results**

Current issues:
- Missing odds = can't analyze ~38% of fights
- Wrong odds = incorrect strategy performance
- Need clean data for reliable results!

