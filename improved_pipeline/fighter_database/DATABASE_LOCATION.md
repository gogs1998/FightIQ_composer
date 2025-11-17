# Fighter Database Location

## Database File

**Location:** `improved_pipeline/fighter_database/fighters.db`

**Full Path:** `D:\Cursor\FightIQ Composer\improved_pipeline\fighter_database\fighters.db`

## How to Access

### From Python
```python
import sys
import os
sys.path.insert(0, 'improved_pipeline/fighter_database')

from fighter_db import FighterDatabase

# Database is in the same directory as fighter_db.py
db = FighterDatabase('fighters.db')  # Relative path
# OR
db = FighterDatabase('improved_pipeline/fighter_database/fighters.db')  # Full path
```

### From Command Line
```bash
cd improved_pipeline/fighter_database
sqlite3 fighters.db
```

## Database Contents

- **2,615 fighters** (validated)
- **Fight history** (all fights)
- **Validation log** (all validations)
- **Integrity checks** (hash verification)

## Quick Check

```python
from fighter_database.fighter_db import FighterDatabase
db = FighterDatabase('improved_pipeline/fighter_database/fighters.db')
print(f"Fighters: {len(db.get_all_fighters())}")
```

## Files in fighter_database/

- `fighters.db` - **The database file** (SQLite)
- `fighter_db.py` - Database interface
- `populate_from_dataset.py` - Population script
- `update_fighter_record.py` - Manual updates
- `web_api.py` - Web API
- `test_database.py` - Tests
- Documentation files (.md)



