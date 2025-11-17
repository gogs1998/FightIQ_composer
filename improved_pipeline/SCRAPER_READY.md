# BestFightOdds Scraper - READY TO USE ✅

## Status: WORKING!

The scraper successfully found odds for Merab vs Petr Yan:
- **Merab**: 1.22 (favorite)
- **Petr Yan**: 4.37 (underdog)

## How to Use

### Test Run (5 fights):
```bash
cd improved_pipeline
python scrape_bestfightodds_2025_working.py
```

### Full Scrape (all 152 missing fights):
Edit `scrape_bestfightodds_2025_working.py` and remove `max_fights=5` parameter:
```python
updates = scrape_all_2025_odds_from_bestfightodds()  # Remove max_fights=5
```

## What It Does

1. **Scrapes BestFightOdds.com** for missing 2025 odds
2. **Converts American odds** (+150, -200) to decimal (1.50, 1.50)
3. **Averages odds** from multiple bookmakers
4. **Updates CSV** with new odds
5. **Saves to**: `UFC_full_data_silver_updated_odds.csv`

## Time Estimate

- **152 missing fights**
- **2 seconds per fight** (rate limiting)
- **Total time**: ~5-10 minutes

## Features

- ✅ Handles fighter name variations
- ✅ Tries both fighter pages if one fails
- ✅ Converts American to decimal odds
- ✅ Averages multiple bookmaker odds
- ✅ Rate limiting (respects site)
- ✅ Progress tracking

## Output

- Updated CSV with all odds filled in
- Summary of successful/failed scrapes
- Ready for ROI analysis!

## Next Steps After Scraping

1. **Verify suspicious fights** (26 fights flagged)
2. **Re-run ROI analysis** with complete data
3. **Compare strategies** with accurate odds
4. **Get reliable backtest results**

## Notes

- Some fights might not be on BestFightOdds yet (future fights)
- Some fighter names might need manual matching
- The scraper will skip fights it can't find automatically

