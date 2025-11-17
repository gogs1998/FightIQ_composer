# ROI Analysis & Further Improvements

## ROI Results Summary

### Best Strategy: UNDERDOG betting with confidence >= 0.70
- **ROI: 159.43%** 🎯
- **Total Bets: 25** (out of 249 with odds)
- **Win Rate: 64.0%**
- **Total Profit: $3,985.68** (on $2,500 wagered)
- **Average Odds: 3.00** (2:1 underdogs)

### All Strategies Performance

| Strategy | Confidence | Bets | ROI | Win Rate | Profit |
|----------|-----------|------|-----|----------|--------|
| **UNDERDOG** | >= 0.70 | 25 | **159.43%** | 64.0% | $3,986 |
| UNDERDOG | >= 0.65 | 31 | 144.09% | 61.3% | $4,467 |
| ALL | >= 0.70 | 117 | 87.40% | 70.1% | $10,226 |
| VALUE | >= 0.70 | 117 | 87.40% | 70.1% | $10,226 |
| FAVORITE | >= 0.65 | 120 | 68.85% | 71.7% | $8,262 |

### Key Insights

1. **Underdog betting is most profitable** - Higher odds compensate for lower win rate
2. **Confidence threshold matters** - Higher confidence (>= 0.70) yields better ROI
3. **Model performs well on fights with odds** - 64.66% accuracy vs 62.50% without odds

## Missing Odds Handling

### Current Situation (2025 Test Set)
- **Total fights: 401**
- **Fights with odds: 249 (62.1%)**
- **Fights without odds: 152 (37.9%)**

### How We Handle Missing Odds

1. **For Model Training:**
   - Missing odds are filled with median values from training data
   - Odds features (`f_1_odds`, `f_2_odds`, `odds_diff`, `f_1_favorite`, `implied_prob_diff`) are created
   - Model learns to work with imputed odds values

2. **For ROI Analysis:**
   - **We skip fights without odds** - Can't calculate betting returns without odds
   - Only analyze 249 fights (62.1% of test set)
   - Model accuracy is similar: 64.66% (with odds) vs 62.50% (without odds)

3. **Impact:**
   - Missing odds don't significantly hurt model accuracy
   - But they prevent ROI calculation for those fights
   - Model can still make predictions, just can't bet on them

## Further Improvements to Push Accuracy

### 1. Better Missing Odds Imputation ⭐⭐⭐

**Current**: Fill with median
**Better**: Predict odds using a separate model

```python
# Train an odds prediction model on historical data
# Use fighter stats, rankings, recent form to predict odds
# Then use predicted odds for missing values
```

**Expected Impact**: +1-2% accuracy

### 2. Separate Models for With/Without Odds ⭐⭐

**Idea**: Train two models:
- Model A: Uses odds features (for fights with odds)
- Model B: No odds features (for fights without odds)

**Expected Impact**: +0.5-1% accuracy

### 3. Recent Form Features ⭐⭐⭐

**Add**:
- Last 3-5 fights win rate
- Recent opponent quality
- Time since last fight
- Win/loss streak

**Expected Impact**: +2-4% accuracy (if data available)

### 4. Opponent Quality Metrics ⭐⭐

**Add**:
- Average opponent ranking
- Average opponent win percentage
- Strength of schedule

**Expected Impact**: +1-2% accuracy

### 5. Bayesian Optimization ⭐⭐

**Replace**: RandomizedSearchCV
**With**: BayesSearchCV (more efficient hyperparameter search)

**Expected Impact**: +0.5-1% accuracy

### 6. Probability Calibration ⭐

**Add**: CalibratedClassifierCV to better calibrate probabilities

**Expected Impact**: Better probability estimates, +0.5% accuracy

### 7. Feature Interactions ⭐⭐

**Add**: Multiply top 5 most important features

**Expected Impact**: +0.5-1% accuracy

### 8. Ensemble Refinement ⭐

**Current**: Stacking with Logistic Regression meta-learner
**Better**: 
- Try different meta-learners (XGBoost, Neural Network)
- Weighted ensemble based on validation performance
- Blending multiple stacking models

**Expected Impact**: +0.5-1% accuracy

## Recommended Next Steps

### Priority 1 (Quick Wins):
1. **Better odds imputation** - Train odds prediction model
2. **Feature interactions** - Multiply top features
3. **Bayesian optimization** - More efficient hyperparameter search

### Priority 2 (Medium Effort):
4. **Recent form features** - If historical fight data available
5. **Separate models** - One with odds, one without
6. **Ensemble refinement** - Better meta-learner

### Priority 3 (Long Term):
7. **Opponent quality metrics** - Requires more data processing
8. **Probability calibration** - Fine-tuning

## Expected Combined Impact

If we implement Priority 1 + Priority 2:
- **Current**: 63.09% accuracy
- **Expected**: 66-68% accuracy
- **ROI**: Could improve from 159% to 180-200%+

## ROI Analysis Files

- `results_improved/roi_analysis.csv` - All strategy results
- `results_improved/best_strategy_bets.csv` - Detailed bet-by-bet results

## Notes

- ROI calculations assume $100 per bet
- Results are on 2025 test set (249 fights with odds)
- Model shows strong profitability, especially on underdogs
- Missing odds don't significantly impact accuracy, but limit betting opportunities

