# Quick Validation Guide

## ⚠️ CRITICAL: Always Validate Before Predictions

**The bug:** Fighter stats were being swapped (opponent stats instead of fighter stats). This is now fixed, but we need safeguards.

## ✅ Quick Check (30 seconds)

Before making predictions, run:
```bash
python validate_before_predictions.py
```

**If it says "✅ ALL VALIDATIONS PASSED"** → Safe to proceed  
**If it says "❌ VALIDATION FAILED"** → DO NOT proceed, fix the bug first

## 🔍 What Gets Checked

1. **Takedown averages** - Must match within 0.01
2. **Total fights** - Must match exactly  
3. **Fighter names** - Must match exactly
4. **Win percentages** - Must match within 0.1%

## 📋 Validation Layers

### Layer 1: Built-in (Automatic)
- Runs automatically when calling `add_manual_fights()`
- Catches errors immediately
- Raises exception if stats are wrong

### Layer 2: Pre-Prediction Script
- Run manually before predictions
- Verifies all fights
- Runs unit tests

### Layer 3: Unit Tests
- Tests known fighters (JDM, Bo Nickal)
- Ensures extraction logic works correctly

## 🚨 Red Flags

If you see any of these, stats are probably wrong:
- Boxer has high takedowns (e.g., JDM with 2+ TD)
- New fighter has many fights (e.g., Bo Nickal with 20+ fights)
- Model confidence changes dramatically after a fix

## 📝 Example Output

```
✅ ALL VALIDATIONS PASSED
✅ ALL TESTS PASSED
✅ Safe to proceed with predictions
```

OR

```
❌ VALIDATION FAILED
❌ DO NOT PROCEED WITH PREDICTIONS
❌ Fix the stat extraction bug first
```

## 🛠️ If Validation Fails

1. Check the error message
2. Look at `predict_ufc_322.py` line ~604 (validation code)
3. Verify fighter names match dataset exactly
4. Check if fighter exists in dataset
5. Fix the bug, then re-run validation

## 📚 Full Documentation

See `SAFEGUARDS_AND_TESTS.md` for complete details.



