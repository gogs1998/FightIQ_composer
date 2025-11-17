# Duplicate Files to Remove

Based on Claude's review, these duplicate files should be removed. Keep only the canonical version in `improved_pipeline/`.

## Main Pipeline Duplicates

**Keep:** `improved_pipeline/main_pipeline.py`

**Remove:**
- `main_pipeline_improved.py`
- `main_pipeline_final.py`
- `main_pipeline_optimized.py`
- `main_pipeline_ultimate.py`
- `main_pipeline_70percent.py`
- `main_pipeline_fast.py`
- `main_pipeline.py` (root level, if different from improved_pipeline version)

## Data Preprocessing Duplicates

**Keep:** `improved_pipeline/data_preprocessing.py`

**Remove:**
- `data_preprocessing_ultimate.py`
- `data_preprocessing_enhanced.py`
- `data_preprocessing.py` (root level, if different)

## Model Training Duplicates

**Keep:** `improved_pipeline/model_training.py`

**Remove:**
- `model_training_optimized.py`
- `model_training_ultimate.py`
- `model_training_fast.py`
- `model_training.py` (root level, if different)

## Action Plan

1. **Verify canonical versions** - Ensure `improved_pipeline/` versions are the most recent/complete
2. **Backup** - Create backup before deletion
3. **Delete duplicates** - Remove all variant files
4. **Update imports** - Fix any imports that reference deleted files
5. **Test** - Run tests to ensure nothing broke

## Scripts to Move to `scripts/` Directory

These should be organized, not deleted:

### Scraping Scripts (move to `scripts/scraping/`)
- `scrape_*.py` (30+ files)

### Debugging Scripts (move to `scripts/debugging/`)
- `debug_*.py`
- `check_*.py`
- `verify_*.py`
- `test_*.py` (test utilities, not pytest tests)

### Analysis Scripts (move to `scripts/analysis/`)
- `roi_analysis*.py`
- `backtest*.py`
- `betting_simulation*.py`
- `explain_model_picks*.py`

### Prediction Scripts (move to `scripts/predictions/`)
- `predict_*.py` (except core prediction logic)

## Notes

- Keep `improved_pipeline/tests/` - these are pytest tests
- Keep `improved_pipeline/new_pipeline/` - new architecture
- Keep `improved_pipeline/fighter_database/` - database system
- Keep `improved_pipeline/utils/` - utility modules

