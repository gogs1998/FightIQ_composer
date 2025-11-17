# UFC 322 Predictions - Quick Start

## The Problem

UFC 322 isn't in the dataset yet. You need to add fights manually.

## Quick Steps

### 1. Find Fighter Names
```bash
python find_fighter_names.py "Fighter Name"
```

### 2. Edit `predict_ufc_322_manual.py`
Add fights to `UFC_322_FIGHTS` list (see file for format)

### 3. Run Predictions
```bash
python predict_ufc_322_manual.py
```

## What You Get

✅ **Full transparency**:
- Which model (StackingClassifier)
- All 52 features used
- Feature values for each fight
- Model probabilities
- Betting recommendations
- Confidence levels

✅ **Documentation**:
- Complete report with all details
- Model performance metrics
- Warnings and limitations

✅ **No bullshit**:
- Honest about 65.86% accuracy
- Clear about what model can/can't do
- Based on 2025 best strategy (81.36% ROI)

## Model Info

- **Type**: StackingClassifier (XGBoost + LightGBM + CatBoost)
- **Accuracy**: 65.86% (2025 fights with odds)
- **Best Strategy**: UNDERDOG with 75% confidence
- **2025 ROI**: 81.36%

## Important

⚠️ **Model is NOT 100% accurate. You WILL lose bets.**
⚠️ **Past performance does NOT guarantee future results.**
⚠️ **Always bet responsibly.**

See `UFC_322_PREDICTION_GUIDE.md` for full details.



