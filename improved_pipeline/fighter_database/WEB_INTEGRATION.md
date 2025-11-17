# Web Integration - Pre-Fight Stats Display

## Overview

The fighter database provides clean JSON APIs perfect for displaying pre-fight stats on a website.

## Use Cases

### 1. **Pre-Fight Stats Page**
Display comprehensive stats before a fight:
- Fighter records
- Career statistics
- Head-to-head history
- Physical attributes
- Comparison metrics

### 2. **Fighter Profile Pages**
Show detailed fighter information:
- Complete record
- Career stats
- Recent fights
- Physical attributes

### 3. **Fight Comparison Widget**
Side-by-side comparison:
- Win percentages
- Takedown averages
- Striking stats
- Experience
- Physical advantages

## API Endpoints

### Get Fighter Stats
```
GET /api/fighter/<name>
```

**Response:**
```json
{
  "name": "Sean O'Malley",
  "record": {
    "wins": 18,
    "losses": 3,
    "draws": 0,
    "total_fights": 21,
    "win_percentage": 85.7,
    "record_string": "18-3-0"
  },
  "stats": {
    "takedowns_per_15min": 0.29,
    "strikes_landed_per_min": 6.70,
    "strike_accuracy": 61.0,
    ...
  },
  "physical": {
    "height_cm": 180.0,
    "height_ft": 5.9,
    "reach_cm": 183.0,
    "reach_inches": 72.0,
    ...
  }
}
```

### Get Fight Comparison
```
GET /api/fight-comparison?fighter_1=Sean O'Malley&fighter_2=Merab Dvalishvili
```

**Response:**
```json
{
  "fighter_1": { ... },
  "fighter_2": { ... },
  "comparison": {
    "win_percentage": {
      "fighter_1": 85.7,
      "fighter_2": 84.0,
      "advantage": "Sean O'Malley",
      "difference": 1.7
    },
    "takedowns": {
      "fighter_1": 0.29,
      "fighter_2": 6.09,
      "advantage": "Merab Dvalishvili",
      "difference": 5.80
    },
    ...
  },
  "head_to_head": {
    "total_fights": 2,
    "fighter_1_wins": 0,
    "fighter_2_wins": 2,
    "history": [...]
  }
}
```

### Get Upcoming Fight Stats
```
GET /api/upcoming-fight?fighter_1=Sean O'Malley&fighter_2=Merab Dvalishvili&event_date=2025-12-01&event_name=UFC 300
```

Perfect for pre-fight pages!

### Search Fighters
```
GET /api/search?q=O'Malley&limit=10
```

## Example Website Integration

### React Component Example
```javascript
// PreFightStats.jsx
import { useEffect, useState } from 'react';

function PreFightStats({ fighter1, fighter2, eventDate, eventName }) {
  const [stats, setStats] = useState(null);
  
  useEffect(() => {
    fetch(`/api/upcoming-fight?fighter_1=${fighter1}&fighter_2=${fighter2}&event_date=${eventDate}&event_name=${eventName}`)
      .then(res => res.json())
      .then(data => setStats(data));
  }, [fighter1, fighter2]);
  
  if (!stats) return <div>Loading...</div>;
  
  return (
    <div className="pre-fight-stats">
      <h2>{stats.event.name} - {stats.event.date}</h2>
      
      <div className="fighters">
        <FighterCard fighter={stats.fighter_1} />
        <FighterCard fighter={stats.fighter_2} />
      </div>
      
      <ComparisonTable comparison={stats.comparison} />
      
      {stats.head_to_head.total_fights > 0 && (
        <HeadToHead history={stats.head_to_head} />
      )}
    </div>
  );
}
```

### Python Flask Example
```python
from fighter_database.web_api import create_flask_app

app = create_flask_app()

if __name__ == '__main__':
    app.run(debug=True)
```

## Benefits for Website

1. **Validated Data**
   - All stats are verified
   - Consistent format
   - No errors

2. **Easy to Use**
   - Simple JSON API
   - Clean responses
   - Well-documented

3. **Always Up-to-Date**
   - Database updates automatically
   - Fresh stats for every fight
   - No stale data

4. **Rich Data**
   - Complete fighter profiles
   - Head-to-head history
   - Comparison metrics
   - Physical attributes

5. **Fast**
   - SQLite database
   - Indexed queries
   - Cached responses possible

## Data Format

All stats are provided in web-friendly format:
- Percentages as numbers (0-100)
- Heights in both cm and feet/inches
- Reach in both cm and inches
- Records as strings ("18-3-0")
- Dates in ISO format

## Security

- Read-only API (no modifications)
- Input validation
- SQL injection protection
- Rate limiting recommended

## Next Steps

1. Populate database
2. Set up Flask/FastAPI server
3. Create frontend components
4. Deploy website
5. Auto-update from scrapes



