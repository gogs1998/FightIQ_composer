# Backtest Results - 91% ROI Strategy

## Strategy Details
- **Strategy**: ALL (bet on predicted winner)
- **Confidence Threshold**: >= 65%
- **Starting Bankroll**: £1,000
- **Bet Amount**: £50 per fight
- **Expected ROI**: ~91% (from validation set analysis)

## Actual Results on 2025 Test Set

### Summary
- **Total Bets**: 139
- **Wins**: 68 ✅
- **Losses**: 71 ❌
- **Win Rate**: 48.9%
- **Starting Bankroll**: £1,000.00
- **Final Bankroll**: £729.49
- **Total Profit**: **-£270.51** ❌
- **ROI**: **-3.89%** ❌

### Comparison with Validation Set

| Metric | Validation (2018-2024) | Test (2025) | Difference |
|--------|----------------------|-------------|------------|
| **ROI** | +91.28% ✅ | -3.89% ❌ | -95.17% |
| **Win Rate** | 69.9% | 48.9% | -21.0% |
| **Total Bets** | 146 | 139 | -7 |

## Key Findings

### ⚠️ Significant Overfitting Detected

The model achieved excellent performance on the validation set (91% ROI) but performs poorly on the test set (-3.89% ROI). This indicates:

1. **Model Overfitting**: The model learned patterns specific to 2018-2024 that don't generalize to 2025
2. **Temporal Drift**: Fight dynamics may have changed between 2024 and 2025
3. **Validation Set Bias**: The validation set may not be representative of future performance

### What This Means

- **Don't trust validation ROI**: It's not predictive of real-world performance
- **Need more regularization**: Model is too complex for the data
- **Test set is the truth**: -3.89% ROI is what we'd actually get

## Recommendations

1. **Reduce Model Complexity**: More regularization, simpler models
2. **Better Feature Engineering**: Focus on features that generalize across time
3. **More Aggressive Validation**: Use stricter validation to catch overfitting earlier
4. **Separate Models**: Train different models for different time periods
5. **Lower Confidence Threshold**: Maybe 65% is too high - try 60% or 55%

## Files Generated

- `results_improved/backtest_91_percent_roi.csv` - Detailed bet-by-bet results
- `results_improved/backtest_91_percent_roi.txt` - Human-readable report

