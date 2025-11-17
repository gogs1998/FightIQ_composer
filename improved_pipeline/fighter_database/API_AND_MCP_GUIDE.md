# Fighter Database API and MCP Server Guide

## Overview

The fighter database now includes:
1. **Additional Statistics** - Recent form, performance by round, title fight stats, etc.
2. **REST API** - Full-featured HTTP API for web integration
3. **MCP Server** - Model Context Protocol server for LLM access

## Additional Statistics

### Available Stats

1. **Recent Form**
   - Last 5 fights with outcomes
   - Current win/loss streak
   - Recent form record

2. **Performance by Round**
   - Finishes by round (1-5)
   - Most common finish round

3. **Title Fight Performance**
   - Title fight record
   - Title fight win rate

4. **Weight Class Performance**
   - Performance by weight class
   - Primary weight class

5. **Ranked Opponent Performance**
   - Record vs ranked opponents
   - Record vs unranked opponents
   - Win rates for each

6. **Average Fight Time**
   - Average fight duration
   - Average finish round

## REST API

### Installation

```bash
pip install flask flask-cors
```

### Running the Server

```bash
cd improved_pipeline/fighter_database
python rest_api.py
```

Server runs on `http://localhost:5000`

### Endpoints

#### Health Check
```
GET /api/health
```

#### Get Fighter Stats
```
GET /api/fighter/<name>?include_additional=true
```

Example:
```bash
curl http://localhost:5000/api/fighter/Jon%20Jones
```

#### List Fighters (Paginated)
```
GET /api/fighters?page=1&per_page=50&search=jones
```

#### Compare Fighters
```
GET /api/fight-comparison?fighter_1=Jon%20Jones&fighter_2=Daniel%20Cormier
```

#### Get Upcoming Fight Stats
```
GET /api/upcoming-fight?fighter_1=Jon%20Jones&fighter_2=Daniel%20Cormier&event_date=2025-01-15&event_name=UFC%20300
```

#### Search Fighters
```
GET /api/search?q=jones&limit=10
```

#### Database Statistics
```
GET /api/stats/summary
```

### Response Format

All endpoints return JSON. Example fighter response:

```json
{
  "name": "Jon Jones",
  "record": {
    "wins": 28,
    "losses": 1,
    "draws": 0,
    "total_fights": 30,
    "win_percentage": 90.3,
    "record_string": "28-1-0"
  },
  "stats": {
    "takedowns_per_15min": 1.89,
    "strikes_landed_per_min": 4.38,
    "strike_accuracy": 58.0,
    ...
  },
  "finish_statistics": {
    "finish_rate": 54.5,
    "ko_tko_wins": 6,
    "submission_wins": 6,
    "decision_wins": 10,
    ...
  },
  "additional_stats": {
    "recent_form": {
      "last_5_fights": [...],
      "win_streak": 3,
      "loss_streak": 0,
      "recent_form": "3W-2L-0D"
    },
    "performance_by_round": {...},
    "title_fight_performance": {...},
    ...
  }
}
```

## MCP Server

### What is MCP?

Model Context Protocol (MCP) allows LLMs to access tools and resources. This MCP server exposes the fighter database to LLMs.

### Usage

The MCP server reads from stdin and writes to stdout, following the MCP protocol.

### Available Tools

1. **get_fighter_stats**
   - Get comprehensive fighter statistics
   - Parameters: `fighter_name`, `include_additional` (optional)

2. **compare_fighters**
   - Compare two fighters head-to-head
   - Parameters: `fighter_1`, `fighter_2`

3. **search_fighters**
   - Search for fighters by name
   - Parameters: `query`, `limit` (optional)

4. **get_upcoming_fight_stats**
   - Get pre-fight statistics
   - Parameters: `fighter_1`, `fighter_2`, `event_date` (optional), `event_name` (optional)

5. **get_database_stats**
   - Get database summary statistics
   - No parameters

### Testing the MCP Server

```bash
cd improved_pipeline/fighter_database
python mcp_server.py
```

### Integration with Cursor/LLMs

To use with Cursor or other MCP-compatible tools:

1. Add to your MCP configuration:
```json
{
  "mcpServers": {
    "fighter-database": {
      "command": "python",
      "args": ["path/to/mcp_server.py"],
      "env": {}
    }
  }
}
```

2. The LLM can then call tools like:
   - `get_fighter_stats(fighter_name="Jon Jones")`
   - `compare_fighters(fighter_1="Jon Jones", fighter_2="Daniel Cormier")`

## Example Usage

### Python API Usage

```python
from web_api import FighterWebAPI

api = FighterWebAPI('fighters.db')

# Get fighter stats
jones_stats = api.get_fighter_json('Jon Jones', include_additional=True)
print(json.dumps(jones_stats, indent=2))

# Compare fighters
comparison = api.get_fight_comparison_json('Jon Jones', 'Daniel Cormier')
print(json.dumps(comparison, indent=2))

# Search
results = api.search_fighters('jones', limit=5)
print(json.dumps(results, indent=2))
```

## Next Steps

1. **Add Authentication** - For production use
2. **Rate Limiting** - Prevent abuse
3. **Caching** - Improve performance
4. **WebSocket Support** - Real-time updates
5. **GraphQL API** - Alternative to REST
6. **More Statistics** - Performance by venue, country, etc.



