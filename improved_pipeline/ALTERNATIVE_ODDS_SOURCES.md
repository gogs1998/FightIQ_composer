# Alternative Odds Sources for 2025 UFC Fights

## Problem
- BestFightOdds doesn't have all 2025 fights (many are future events)
- Need alternative sources for missing odds

## Available Sources

### 1. **BestFightOdds.com** ✅ (Primary - Already Working)
- **Pros**: Free, historical data, easy to scrape
- **Cons**: Doesn't have future fights
- **Status**: ✅ Working (tested with Merab vs Petr Yan)

### 2. **OddsPortal.com** 🔄 (Aggregator)
- **Pros**: Aggregates odds from multiple bookmakers
- **Cons**: May not have historical UFC data
- **URL**: https://www.oddsportal.com
- **Status**: ⚠️ Need to implement parsing

### 3. **Tapology.com** 🔄 (MMA Site)
- **Pros**: MMA-focused, sometimes has odds
- **Cons**: Not primarily a betting site
- **URL**: https://www.tapology.com
- **Status**: ⚠️ Need to check if they have odds

### 4. **ESPN.com** 🔄 (Sports)
- **Pros**: Sometimes has UFC betting odds
- **Cons**: Not always available, may be behind paywall
- **URL**: https://www.espn.com/mma
- **Status**: ⚠️ Need to check structure

### 5. **Sherdog.com** 🔄 (MMA Database)
- **Pros**: Comprehensive MMA database
- **Cons**: Not primarily for betting odds
- **URL**: https://www.sherdog.com
- **Status**: ⚠️ Unlikely to have odds

### 6. **The Action Network** 🔄 (Betting Site)
- **Pros**: Sports betting focused
- **Cons**: May require subscription, rate limits
- **URL**: https://www.actionnetwork.com
- **Status**: ⚠️ Need to check

### 7. **Betting Sites Directly** ⚠️ (DraftKings, FanDuel, etc.)
- **Pros**: Most up-to-date odds
- **Cons**: 
  - May violate Terms of Service
  - Rate limiting
  - Requires API keys (if available)
  - May not have historical data
- **Status**: ⚠️ Not recommended (ToS issues)

### 8. **UFCStats.com** 🔄 (Official UFC Stats)
- **Pros**: Official source
- **Cons**: Unlikely to have betting odds
- **URL**: http://www.ufcstats.com
- **Status**: ⚠️ Probably no odds

### 9. **The Odds API** 💰 (Paid Service)
- **Pros**: Reliable, historical data available
- **Cons**: Paid (~$10/month)
- **URL**: https://the-odds-api.com/
- **Status**: ⚠️ Requires API key

### 10. **Sportsbook APIs** 💰 (DraftKings, FanDuel APIs)
- **Pros**: Official, reliable
- **Cons**: 
  - Usually require API keys
  - May be paid
  - Rate limits
  - May not allow historical scraping
- **Status**: ⚠️ Complex setup

## Recommendation

### Best Options:
1. **BestFightOdds** - Already working, use for available fights
2. **OddsPortal** - Try implementing (aggregator, might have more)
3. **The Odds API** - If budget allows (~$10/month)

### For Future Fights:
- **Wait for events to happen** - Odds will appear on BestFightOdds as events approach
- **Set up periodic scraping** - Run scraper weekly to catch new odds
- **Manual entry** - For critical fights, manually verify and enter

## Implementation Status

- ✅ BestFightOdds scraper - Working
- ⚠️ Other sources - Need implementation
- 💰 Paid services - Need API keys

## Next Steps

1. **Implement OddsPortal scraper** (most promising free alternative)
2. **Test The Odds API** (if budget allows)
3. **Set up periodic scraping** for new events
4. **Manual verification** for suspicious odds

