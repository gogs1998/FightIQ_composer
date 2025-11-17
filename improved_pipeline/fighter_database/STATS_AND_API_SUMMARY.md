# Fighter Database - Stats, APIs, and MCP Server

## Overview

The fighter database now includes comprehensive statistics, REST APIs, and an MCP server for LLM access.

## Available Statistics

### Core Stats (in database)
- **Record**: Wins, losses, draws, no contests
- **Win percentage**: Career win rate
- **Finish Statistics**: 
  - KO/TKO wins/losses and rates
  - Submission wins/losses and rates
  - Decision wins/losses and rates
  - Overall finish rate
- **Striking Stats**: SLpM, accuracy, absorbed, defense
- **Grappling Stats**: Takedowns, submissions, accuracy, defense
- **Physical Attributes**: Height, reach, weight, stance

### Additional Stats (calculated on-demand)
- **Recent Form**: 
  - Last 5 fights record
  - Current win/loss streak
  - Recent finish rate
- **Performance by Round**: 
  - Win rate per round
  - Finish rate per round
- **Title Fight Stats**: 
  - Title fight record
  - Title fight win rate
- **Weight Class Stats**: 
  - Performance by weight class
  - Win rate per weight class
- **Fight Duration**: 
  - Average rounds
  - Average finish round
  - Distance vs finish breakdown

## Web API

### Endpoints

#### 1. Get Fighter Stats
```
GET /api/fighter/<name>
```

Returns comprehensive fighter statistics including:
- Record and win percentage
- Finish statistics
- Striking and grappling stats
- Physical attributes
- Additional stats (recent form, performance by round, etc.)

**Example:**
```bash
curl http://localhost:5000/api/fighter/Jon%20Jones
```

#### 2. Compare Fighters
```
GET /api/fight-comparison?fighter_1=<name>&fighter_2=<name>
```

Returns side-by-side comparison including:
- Full stats for both fighters
- Head-to-head record
- Advantages in key metrics

**Example:**
```bash
curl "http://localhost:5000/api/fight-comparison?fighter_1=Sean%20O'Malley&fighter_2=Merab%20Dvalishvili"
```

#### 3. Search Fighters
```
GET /api/search?q=<query>&limit=<limit>
```

Returns list of matching fighters with basic stats.

**Example:**
```bash
curl "http://localhost:5000/api/search?q=Jones&limit=5"
```

#### 4. Upcoming Fight Stats
```
GET /api/upcoming-fight?fighter_1=<name>&fighter_2=<name>&event_date=<date>&event_name=<name>
```

Returns pre-fight statistics perfect for website display.

### Running the API Server

```python
from fighter_database.web_api import create_flask_app

app = create_flask_app()
app.run(host='0.0.0.0', port=5000)
```

Or:

```bash
python -m fighter_database.web_api
```

## MCP Server

### Overview

The MCP (Model Context Protocol) server provides LLM access to the fighter database, allowing AI assistants to query fighter statistics directly.

### Installation

```bash
pip install mcp
```

### Configuration

Add to your MCP client configuration (Cursor, Claude Desktop, etc.):

```json
{
  "mcpServers": {
    "fighter-database": {
      "command": "python",
      "args": ["D:/Cursor/FightIQ Composer/improved_pipeline/fighter_database/mcp_server.py"],
      "cwd": "D:/Cursor/FightIQ Composer/improved_pipeline/fighter_database"
    }
  }
}
```

### Available Tools

#### 1. `get_fighter_stats`
Get comprehensive statistics for a fighter.

**Parameters:**
- `fighter_name` (string): Full name of the fighter

**Example LLM Query:**
- "What are Jon Jones' finish statistics?"
- "Show me Sean O'Malley's recent form"
- "What's Jon Jones' performance by round?"

#### 2. `compare_fighters`
Compare two fighters side-by-side.

**Parameters:**
- `fighter_1` (string): Name of first fighter
- `fighter_2` (string): Name of second fighter

**Example LLM Query:**
- "Compare Sean O'Malley and Merab Dvalishvili"
- "Who has better finish rate between Jon Jones and Daniel Cormier?"

#### 3. `search_fighters`
Search for fighters by name.

**Parameters:**
- `query` (string): Search query
- `limit` (integer, optional): Maximum results

**Example LLM Query:**
- "Find fighters with 'Silva' in their name"
- "Search for fighters named Jones"

### Running the MCP Server

```bash
python mcp_server.py
```

The server communicates via stdio using the MCP protocol.

### Testing Without MCP

```bash
python mcp_server.py
```

This will run example queries and display results.

## Example Usage

### Python API

```python
from fighter_database.web_api import FighterWebAPI

api = FighterWebAPI()

# Get fighter stats
stats = api.get_fighter_json("Jon Jones")
print(stats)

# Compare fighters
comparison = api.get_fight_comparison_json("Sean O'Malley", "Merab Dvalishvili")
print(comparison)

# Search
results = api.search_fighters("Jones", limit=5)
print(results)
```

### MCP Server (via LLM)

Once configured, you can ask your LLM:

- "What are Jon Jones' finish statistics?"
- "Compare Sean O'Malley and Merab Dvalishvili"
- "What's Jon Jones' recent form?"
- "How does Jon Jones perform in title fights?"
- "Find fighters with 'Silva' in their name"

## Data Structure

### Fighter Record JSON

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
  "finish_statistics": {
    "finish_rate": 54.5,
    "ko_tko_wins": 6,
    "submission_wins": 6,
    "decision_wins": 10,
    "ko_tko_rate": 27.3,
    "submission_rate": 27.3,
    "decision_rate": 45.5
  },
  "stats": {
    "takedowns_per_15min": 1.89,
    "strikes_landed_per_min": 4.38,
    "strike_accuracy": 58.0,
    ...
  },
  "additional_stats": {
    "recent_form": {
      "last_n_fights": 5,
      "wins": 4,
      "losses": 1,
      "win_streak": 2,
      ...
    },
    "performance_by_round": {
      "round_1": {...},
      "round_2": {...},
      ...
    },
    ...
  }
}
```

## Next Steps

1. **Populate fight_history table**: Run scripts to populate fight history for additional stats
2. **Add more stats**: Performance vs ranked opponents, performance by venue, etc.
3. **Web UI**: Build a website using the REST API
4. **Real-time updates**: Automatically update database when new fights are scraped

## Files

- `fighter_db.py` - Core database interface
- `additional_stats.py` - Additional statistics calculations
- `web_api.py` - REST API endpoints
- `mcp_server.py` - MCP server for LLM access
- `populate_from_dataset.py` - Populate database from CSV
- `update_finish_stats.py` - Update finish statistics

