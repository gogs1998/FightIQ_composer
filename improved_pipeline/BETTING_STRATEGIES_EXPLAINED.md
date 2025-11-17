# Betting Strategies Explained

## Overview

We test 4 different betting strategies to find the most profitable approach:

1. **ALL** - Bet on model's predicted winner
2. **FAVORITE** - Bet on the favorite (lower odds)
3. **UNDERDOG** - Bet on the underdog (higher odds)
4. **VALUE** - Bet when model finds value (model prob > implied prob)

---

## Strategy 1: ALL (Simple Prediction)

### How It Works
- Bet on whoever the model predicts will win
- If model says Fighter 1 wins (prob > 0.5), bet on Fighter 1
- If model says Fighter 2 wins (prob > 0.5), bet on Fighter 2

### Example
```
Fighter 1 odds: 2.0 (even money)
Fighter 2 odds: 1.8 (favorite)
Model prediction: Fighter 1 wins (65% probability)
→ Bet $100 on Fighter 1
```

### Pros
- Simple and straightforward
- Follows model predictions directly
- Good win rate (70.1% at confidence >= 0.70)

### Cons
- Doesn't consider odds value
- May bet on favorites with low payouts
- Lower ROI than value-based strategies

### Results (Confidence >= 0.70)
- **ROI: 87.40%**
- **Win Rate: 70.1%**
- **117 bets**
- **Profit: $10,226**

---

## Strategy 2: FAVORITE (Bet on Favorite)

### How It Works
- Only bet on the favorite (fighter with lower odds)
- If favorite is predicted to win, bet on them
- Skip if underdog is predicted to win

### Example
```
Fighter 1 odds: 2.5 (underdog)
Fighter 2 odds: 1.5 (favorite)
Model prediction: Fighter 2 wins (60% probability)
→ Bet $100 on Fighter 2 (favorite)
```

### Pros
- Higher win rate (71.7% at confidence >= 0.65)
- More conservative approach
- Lower risk per bet

### Cons
- Lower payouts (favorites have lower odds)
- Lower ROI (50-68%)
- Misses profitable underdog opportunities

### Results (Confidence >= 0.65)
- **ROI: 68.85%**
- **Win Rate: 71.7%**
- **120 bets**
- **Profit: $8,262**

---

## Strategy 3: UNDERDOG (Bet on Underdog)

### How It Works
- Only bet on the underdog (fighter with higher odds)
- If underdog is predicted to win, bet on them
- Skip if favorite is predicted to win

### Example
```
Fighter 1 odds: 3.0 (underdog)
Fighter 2 odds: 1.4 (favorite)
Model prediction: Fighter 1 wins (70% probability)
→ Bet $100 on Fighter 1 (underdog)
```

### Pros
- **Highest ROI (159.43% at confidence >= 0.70)**
- Higher payouts when correct
- Takes advantage of market inefficiencies

### Cons
- Lower win rate (64.0% vs 71.7% for favorites)
- Fewer betting opportunities (only 25 bets)
- Higher variance (more risk per bet)

### Results (Confidence >= 0.70)
- **ROI: 159.43%** 🎯
- **Win Rate: 64.0%**
- **25 bets**
- **Profit: $3,986**

---

## Strategy 4: VALUE (Value Betting)

### How It Works
- Compare model probability vs implied probability from odds
- Bet when model probability > implied probability + edge (5%)
- This means the model thinks the fighter is more likely to win than the odds suggest

### Implied Probability Calculation
```
Implied Probability = 1 / (Odds + 1)

Example:
- Fighter 1 odds: 2.0
- Implied prob = 1 / (2.0 + 1) = 0.333 = 33.3%
- If model says Fighter 1 has 40% chance → VALUE! (40% > 33.3% + 5%)
```

### Example
```
Fighter 1 odds: 3.0
Implied probability: 1 / (3.0 + 1) = 25%
Model probability: 35%
Edge: 35% - 25% = 10% (above 5% threshold)
→ Bet $100 on Fighter 1 (value bet)
```

### Pros
- **High ROI (87.40% at confidence >= 0.70)**
- Mathematically sound approach
- Finds market inefficiencies
- Similar to ALL strategy but more selective

### Cons
- Requires good probability calibration
- May miss some profitable bets
- Similar performance to ALL strategy

### Results (Confidence >= 0.70)
- **ROI: 87.40%**
- **Win Rate: 70.1%**
- **117 bets**
- **Profit: $10,226**

---

## Why ALL and VALUE Are Similar

Looking at the results, **ALL** and **VALUE** strategies produce identical results at confidence >= 0.55:

### Why This Happens

1. **Model is well-calibrated**: When model predicts Fighter 1 wins with high confidence, it often aligns with finding value
2. **Confidence threshold**: At >= 0.55, the model is already finding value bets
3. **Market efficiency**: The model's predictions correlate with value opportunities

### Key Difference

- **ALL**: "Bet on predicted winner if confident"
- **VALUE**: "Bet on predicted winner if confident AND odds provide value"

Since we're using confidence thresholds (>= 0.55, 0.60, etc.), the model is already being selective, which naturally filters for value.

---

## Confidence Thresholds Explained

All strategies use confidence thresholds to filter bets:

- **>= 0.00**: Bet on all predictions (no filter)
- **>= 0.55**: Only bet when model is at least 55% confident
- **>= 0.60**: Only bet when model is at least 60% confident
- **>= 0.65**: Only bet when model is at least 65% confident
- **>= 0.70**: Only bet when model is at least 70% confident

### Impact of Higher Thresholds

- **Fewer bets**: Higher threshold = fewer betting opportunities
- **Better ROI**: Higher threshold = better win rate and ROI
- **Less total profit**: Fewer bets = less total profit (but better ROI %)

Example:
- Confidence >= 0.00: 249 bets, 76.63% ROI, $19,080 profit
- Confidence >= 0.70: 117 bets, 87.40% ROI, $10,226 profit

Higher threshold = better ROI but less total profit.

---

## Recommended Strategy

### For Maximum ROI:
**UNDERDOG with confidence >= 0.70**
- ROI: 159.43%
- Best return on investment
- Fewer bets (25) but highest ROI

### For Maximum Profit:
**ALL/VALUE with confidence >= 0.55**
- ROI: 82.92%
- More bets (220)
- Higher total profit potential

### For Balanced Approach:
**ALL/VALUE with confidence >= 0.70**
- ROI: 87.40%
- Good balance of ROI and number of bets
- 117 bets with strong win rate (70.1%)

---

## Summary Table

| Strategy | Best ROI | Best Win Rate | Most Bets | Best For |
|----------|----------|---------------|-----------|----------|
| UNDERDOG | ✅ 159% | 64% | 25 | Maximum ROI |
| ALL | 87% | ✅ 70% | ✅ 117 | Balanced |
| VALUE | 87% | ✅ 70% | ✅ 117 | Balanced |
| FAVORITE | 69% | ✅ 72% | 120 | Conservative |

