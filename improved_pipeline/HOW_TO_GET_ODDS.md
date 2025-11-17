# How to Get Real Odds for UFC 322

## Where to Find Odds

### Best Sources:
1. **BestFightOdds.com** - Aggregates odds from multiple bookmakers
   - Shows best odds for each fighter
   - Historical odds available
   - Free to use

2. **Betting Sites** (if you have accounts):
   - DraftKings
   - BetMGM
   - FanDuel
   - Caesars
   - Bet365

3. **Odds Aggregators:**
   - The Action Network
   - Vegas Insider
   - Odds Shark

### What Format Do We Need?

**Decimal Odds** (what we use):
- Example: +215 American = 3.15 decimal
- Example: -265 American = 1.38 decimal

**Conversion:**
- American to Decimal:
  - Positive (+215): (215/100) + 1 = 3.15
  - Negative (-265): (100/265) + 1 = 1.38

---

## How to Add Odds to the Script

### Option 1: Edit the Script Directly

Open `predict_ufc_322_manual.py` and add odds to each fight:

```python
UFC_322_FIGHTS = [
    {
        'f_1_name': 'Jack Della Maddalena',
        'f_2_name': 'Islam Makhachev',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 3.15,  # ← Add decimal odds here
        'f_2_odds': 1.38   # ← Add decimal odds here
    },
    # ... more fights
]
```

### Option 2: Screenshot and I'll Help

If you screenshot the odds, I can:
1. Convert them to decimal format
2. Add them to the script
3. Re-run predictions with real odds

**What to screenshot:**
- BestFightOdds.com page for UFC 322
- Or betting site odds page
- Make sure fighter names are visible

---

## Quick Reference: American to Decimal Conversion

| American | Decimal | Example |
|----------|---------|---------|
| +100 | 2.00 | Even money |
| +150 | 2.50 | |
| +200 | 3.00 | |
| +215 | 3.15 | JDM |
| -150 | 1.67 | |
| -200 | 1.50 | |
| -265 | 1.38 | Makhachev |

**Formula:**
- Positive: (American/100) + 1
- Negative: (100/abs(American)) + 1

---

## Once You Have Odds

1. **Add them to the script** (or send me screenshot)
2. **Run:** `python predict_ufc_322_manual.py`
3. **Get betting recommendations** based on REAL odds only

---

## Current Status

**Only JDM vs Makhachev has real odds** (you provided them)
- All other fights: NO BET (need real odds)

**Once you add odds for other fights, we can make recommendations!**



