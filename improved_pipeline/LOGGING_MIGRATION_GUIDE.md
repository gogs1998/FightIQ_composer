# Logging Migration Guide

## Overview

We're migrating from `print()` statements to structured logging using Python's `logging` module. This provides:
- Log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- File and console output
- Log rotation
- Filtering capabilities
- Better production debugging

## Quick Start

### 1. Import the logger

```python
from utils.logger import get_logger

logger = get_logger(__name__)
```

### 2. Replace print statements

```python
# Before
print("Processing data...")
print(f"Found {count} records")
print(f"Error: {error}")

# After
logger.info("Processing data...")
logger.info(f"Found {count} records")
logger.error(f"Error: {error}", exc_info=True)  # Include traceback
```

## Conversion Patterns

### Info Messages
```python
# Before
print("Step 1: Loading data")
print(f"Loaded {len(df)} rows")

# After
logger.info("Step 1: Loading data")
logger.info(f"Loaded {len(df)} rows")
```

### Debug Messages
```python
# Before
print(f"Debug: Feature {name} has {count} missing values")

# After
logger.debug(f"Feature {name} has {count} missing values")
```

### Warnings
```python
# Before
print("Warning: Missing data detected")
print(f"Warning: {message}")

# After
logger.warning("Missing data detected")
logger.warning(message)
```

### Errors
```python
# Before
print(f"Error: {error}")
print(f"Failed to load: {e}")

# After
logger.error(f"Error: {error}")
logger.error(f"Failed to load: {e}", exc_info=True)  # Include traceback
```

### Progress/Status Updates
```python
# Before
print("="*80)
print("TRAINING MODELS")
print("-"*80)

# After
logger.info("="*80)
logger.info("TRAINING MODELS")
logger.info("-"*80)
```

## Log Levels

- **DEBUG**: Detailed information for debugging
- **INFO**: General informational messages (default)
- **WARNING**: Warning messages (e.g., missing data)
- **ERROR**: Error messages (e.g., failed operations)
- **CRITICAL**: Critical errors that may stop execution

## File-Specific Logging

For scripts that should log to files:

```python
from utils.logger import setup_logger

logger = setup_logger(
    name=__name__,
    log_file='pipeline.log',
    console=True  # Also log to console
)
```

## Migration Status

### ✅ Completed
- `main_pipeline.py` - Partially migrated (started)

### 🟡 In Progress
- Core pipeline files

### ❌ Not Started
- Scraping scripts (360+ print statements)
- Debug scripts
- Analysis scripts

## Priority Files

1. **High Priority** (Core functionality):
   - `main_pipeline.py`
   - `data_preprocessing.py`
   - `model_training.py`
   - `fighter_database/fighter_db.py`

2. **Medium Priority** (Utilities):
   - `new_pipeline/safe_predictor.py`
   - `fighter_database/web_api.py`
   - `fighter_database/rest_api.py`

3. **Low Priority** (Scripts):
   - Scraping scripts
   - Debug scripts
   - One-off analysis scripts

## Automated Migration (Future)

Consider creating a script to automate migration:

```python
# migrate_print_to_logging.py
import re
import sys

def migrate_file(filepath):
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Add import if not present
    if 'from utils.logger import' not in content:
        # Find first import
        # Add logger import
        pass
    
    # Replace print() with logger.info()
    # (Need careful regex to handle edge cases)
    
    with open(filepath, 'w') as f:
        f.write(content)
```

## Testing After Migration

After migrating a file:
1. Run the script/function
2. Verify logs appear correctly
3. Check log files are created
4. Ensure no functionality is broken

## Notes

- Keep `print()` for user-facing CLI output (e.g., interactive prompts)
- Use `logger` for all internal logging
- Include `exc_info=True` for error logging to capture tracebacks
- Use appropriate log levels (don't log everything as INFO)

