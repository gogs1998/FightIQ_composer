# UFC 322 Prediction Guide - NO BULLSHIT

## What This Does

Makes **transparent, documented predictions** for UFC 322 with:
- ✅ Which model is used (StackingClassifier: XGBoost + LightGBM + CatBoost)
- ✅ All 52 features used
- ✅ Feature values for each fight
- ✅ Model probabilities
- ✅ Betting recommendations based on 2025 best strategy (81.36% ROI)
- ✅ Confidence levels
- ✅ Limitations and warnings

## Model Performance

- **Test Accuracy**: 65.86% (2025 fights with real odds)
- **ROC AUC**: 0.6789
- **Best Strategy**: UNDERDOG with 75% confidence (81.36% ROI in 2025)
- **Warning**: Model is NOT 100% accurate. You WILL lose bets.

## Step 1: Find Fighter Names

Fighter names MUST match the dataset exactly. Use the helper script:

```bash
python find_fighter_names.py "Fighter Name"
```

Or check the dataset directly for exact spelling.

## Step 2: Add UFC 322 Fights

Edit `predict_ufc_322_manual.py` and add fights to `UFC_322_FIGHTS` list:

```python
UFC_322_FIGHTS = [
    {
        'f_1_name': 'Jon Jones',  # Must match dataset exactly
        'f_2_name': 'Stipe Miocic',  # Must match dataset exactly
        'event_date': '2025-11-15',  # This weekend's date
        'event_name': 'UFC 322',
        'f_1_odds': 1.50,  # Optional - decimal odds
        'f_2_odds': 2.50  # Optional - decimal odds
    },
    # Add more fights...
]
```

## Step 3: Run Predictions

```bash
python predict_ufc_322_manual.py
```

## Output

You'll get:
1. **CSV file**: `results_improved/ufc_322_predictions_manual.csv`
   - All predictions in spreadsheet format
   
2. **Full Report**: `results_improved/ufc_322_predictions_full_report.txt`
   - Complete documentation
   - Model info
   - Feature values
   - Betting recommendations
   - Warnings

## Betting Recommendations

Based on 2025 analysis, the model recommends:

1. **UNDERDOG bets** when model confidence >= 75%
   - Best strategy (81.36% ROI)
   - Only bet when model is highly confident

2. **VALUE bets** when model probability > implied probability + 5%
   - Model sees value the market doesn't

3. **NO BET** when confidence is low
   - Better to skip than lose

## Important Warnings

⚠️ **READ THESE BEFORE BETTING:**

1. **Model accuracy is 65.86%** - NOT 100%. You WILL lose bets.
2. **Past performance (81.36% ROI) does NOT guarantee future results.**
3. **2025 was unusual** - favorites struggled. This may not continue.
4. **Always bet responsibly.** Never bet more than you can afford to lose.
5. **Odds may change.** Check current odds before betting.
6. **Model uses historical data.** Recent form/changes not fully captured.
7. **Injuries, weight cuts, and other factors not in model.**

## Bankroll Management

- **Recommended bet size**: 1-2% of bankroll per bet
- **Standard bet in report**: $100 (adjust to your bankroll)
- **Never bet more than you can afford to lose**

## Features Used (52 total)

Key categories:
- Fighter statistics (win %, strikes, takedowns, etc.)
- Physical attributes (height, reach, weight)
- Betting odds (if available)
- Experience and age
- Feature interactions and polynomial features

Full list in the report.

## Troubleshooting

### Fighter Not Found
- Check exact spelling in dataset
- Use `find_fighter_names.py` to search
- Names are case-sensitive

### No Predictions Generated
- Check fighter names match dataset
- Ensure fighters have historical data
- Check error messages in output

### Odds Not Available
- Model can still predict without odds
- Betting recommendations will be limited
- Add odds manually if you have them

## Questions?

Check the full report for complete details on:
- Which model is used
- All feature values
- Why each recommendation was made
- Model limitations



