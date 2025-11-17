# 2025 Betting Results - Easy Summary

## 🎯 What We Did

We built an AI model to predict UFC fights, then bet on 2025 fights using the model's predictions.

## 💰 The Strategy

- **Starting Money**: £1,000
- **Bet Amount**: £50 per fight
- **Strategy**: Bet on UNDERDOGS only (fighters with higher odds)
- **When**: Only bet when the model is 65%+ confident

## 📊 The Results

**See the full report**: `results_improved/betting_report_final.txt`

This file shows:
- Every single bet we placed
- The date and fighters
- Whether we won or lost
- How much money we made/lost
- Running total after each bet

## 🔍 Top 10 Things the Model Looks At

1. **Betting Odds** - What the bookmakers think (most important!)
2. **Win Percentage** - Fighter's career record
3. **Striking Stats** - How many strikes they land
4. **Skill Scores** - Combined fighter ability
5. **Experience** - Number of fights
6. **Age** - Younger fighters often perform better
7. **Physical Stats** - Height, reach, weight
8. **Rankings** - Where fighters are ranked
9. **Grappling** - Takedown and submission skills
10. **Defense** - How well they avoid getting hit

**Full list**: `results_improved/top_50_features.csv`

## 📈 How It Works

1. Model analyzes fighter stats before the fight
2. Predicts who will win with a confidence percentage
3. We only bet when:
   - Model is 65%+ confident
   - Fighter is the underdog (higher odds = bigger payout)
4. Track every bet and see the results

## 💡 Key Insights

- **Betting odds are the best predictor** - The market knows a lot!
- **Underdog betting works** - Higher odds compensate for lower win rate
- **Model accuracy**: 63.84% (better than random 50%)
- **On fights with odds**: 65.86% accuracy (even better!)

## 📁 Files to Show

1. **`betting_report_final.txt`** - Every bet, easy to read
2. **`top_50_features.csv`** - What the model looks at
3. **`betting_report_2025_detailed.csv`** - Spreadsheet version

All files are in: `improved_pipeline/results_improved/`

