# Fix Scripts

Scripts to fix issues identified in Claude's code review.

## Usage

### 1. Remove Duplicate Files

Identifies and archives duplicate pipeline files:

```bash
python scripts/remove_duplicates.py
```

**What it does:**
- Finds variants of `main_pipeline*.py`, `data_preprocessing*.py`, `model_training*.py`
- Keeps canonical versions in `improved_pipeline/`
- Archives duplicates to `archived_duplicates/`

**Before running:** Review which files to keep as canonical.

### 2. Migrate Print to Logging

Replaces `print()` statements with structured logging:

```bash
# Dry run (see what would change)
python scripts/migrate_print_to_logging.py

# Apply changes
python scripts/migrate_print_to_logging.py --apply
```

**What it does:**
- Scans all Python files
- Replaces `print()` with `logger.info()`
- Adds logger imports where needed
- Skips test files and scripts

**Note:** Review changes before applying. Some print statements may need different log levels.

### 3. Reorganize Project Structure

Moves files into organized directory structure:

```bash
python scripts/reorganize_structure.py
```

**What it does:**
- Creates new structure:
  - `src/data/` - Data preprocessing
  - `src/models/` - Model training
  - `src/features/` - Feature engineering
  - `src/evaluation/` - ROI analysis, backtests
  - `src/api/` - API servers
  - `scripts/scraping/` - Web scrapers
  - `scripts/debugging/` - Debug scripts
  - `scripts/analysis/` - Analysis scripts
  - `scripts/prediction/` - Prediction scripts
- Moves files accordingly

**⚠️ WARNING:** This will move files and break imports. You'll need to:
1. Update all imports after running
2. Test thoroughly
3. Update documentation

## Order of Execution

1. **Remove duplicates** (safest, just archives)
2. **Migrate print to logging** (modifies files, but reversible)
3. **Reorganize structure** (most disruptive, do last)

## Backup First!

Always backup your codebase before running these scripts:

```bash
# Create backup
cp -r improved_pipeline improved_pipeline_backup
```

## Testing After Changes

After running scripts, test everything:

```bash
# Run tests
pytest tests/ -v

# Check imports
python -m py_compile improved_pipeline/**/*.py

# Run main pipeline
python improved_pipeline/main_pipeline.py
```

