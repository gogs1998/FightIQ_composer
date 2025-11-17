# Fighter Database Architecture

## Overview

A validated, hashed fighter database that serves as the single source of truth for fighter stats.

## Key Features

### 1. **Validation on Insert**
- Stats must be consistent (wins + losses + draws = total)
- Win percentage must match calculated value
- Records can't decrease (wins/losses can only increase)

### 2. **Integrity Checks**
- Hash-based verification (SHA-256)
- Detect unauthorized changes
- Verify consistency across tables

### 3. **Automatic Updates**
- Add fight → Auto-update fighter records
- Validate → Check consistency
- Hash → Store integrity check

### 4. **Audit Trail**
- Track all changes
- Who updated what
- When updated
- What changed

## Database Schema

### `fighters` Table
- Current fighter stats
- Validated on insert
- Hashed for integrity

### `fight_history` Table
- All fights with results
- Records before/after fight
- Links to fighters

### `validation_log` Table
- All validations performed
- Success/failure status
- Error messages

### `integrity_checks` Table
- Integrity check results
- Timestamp
- Issues found

## Workflow

### Initial Population
```
Raw Dataset → Extract Fighters → Validate → Insert → Hash → Verify
```

### Adding New Fight (from scrape)
```
Scraped Fight → Extract Stats → Validate → Add Fight → Update Records → Hash → Verify
```

### Making Prediction
```
Get Fighter Stats (from DB) → Validate → Use in Model
```

## Benefits

1. **Single Source of Truth**
   - All stats in one place
   - Easy to query
   - Easy to update

2. **Validated Data**
   - Can't insert invalid data
   - Consistency checks
   - Error detection

3. **Integrity Verification**
   - Hash-based checks
   - Detect tampering
   - Verify consistency

4. **Easy Updates**
   - Add fight → Auto-update
   - Validate → Check
   - Hash → Store

5. **Trustworthy**
   - Validated at every step
   - Audit trail
   - Integrity checks

## Usage

### Populate from Dataset
```python
python populate_from_dataset.py
```

### Update from Scrape
```python
from update_from_scrape import update_from_scraped_fight

fight_data = {
    'event_date': '2025-11-15',
    'fighter_1': 'Sean O\'Malley',
    'fighter_2': 'Merab Dvalishvili',
    'winner': 'Merab Dvalishvili',
    # ... other data
}

update_from_scraped_fight(fight_data)
```

### Get Fighter Stats
```python
from fighter_db import FighterDatabase

db = FighterDatabase()
fighter = db.get_fighter('Sean O\'Malley')
print(f"Record: {fighter.wins}-{fighter.losses}-{fighter.draws}")
```

### Verify Integrity
```python
integrity = db.verify_integrity()
if integrity['status'] == 'pass':
    print("✅ Database is valid")
else:
    print(f"❌ Issues found: {integrity['issues']}")
```

## Integration with Prediction Pipeline

The fighter database replaces the raw dataset for fighter stats:

```python
# OLD: Extract from raw dataset (can be wrong)
f1_stats = extract_from_raw_dataset(f1_name)

# NEW: Get from validated database (always correct)
db = FighterDatabase()
f1_stats = db.get_fighter(f1_name)
```

## Next Steps

1. Populate database from existing dataset
2. Verify integrity
3. Update prediction pipeline to use database
4. Set up automatic updates from scrapes
5. Add data freshness checks



