# Fighter Database API & MCP Server

Complete API and MCP server for accessing fighter statistics.

## Features

### Additional Statistics Added
- **Finish Statistics**: KO/TKO, Submission, Decision breakdowns and rates
- **Recent Form**: Last N fights, win/loss streaks, recent record
- **Performance by Round**: Early vs late finishes, performance in different rounds
- **Title Fight Performance**: Record in title fights
- **Average Fight Duration**: How long fights typically last

## REST API Server

### Installation
```bash
pip install flask flask-cors
```

### Run Server
```bash
cd improved_pipeline/fighter_database
python api_server.py
```

### Endpoints

#### Health Check
```
GET /api/health
```

#### Get Fighter Stats
```
GET /api/fighter/<name>?include_additional=true
```
Returns comprehensive fighter statistics including finish stats and additional stats.

#### Get Finish Statistics
```
GET /api/fighter/<name>/finish-stats
```
Returns detailed finish statistics (KO/TKO, submissions, decisions).

#### Get Recent Form
```
GET /api/fighter/<name>/recent-form?last_n=5
```
Returns recent form (last N fights, streaks).

#### Get Additional Stats
```
GET /api/fighter/<name>/additional-stats
```
Returns all additional statistics (recent form, performance by round, title fights, etc.).

#### Compare Fighters
```
GET /api/fight-comparison?fighter_1=Jon%20Jones&fighter_2=Daniel%20Cormier
```
Returns side-by-side comparison with head-to-head record.

#### Search Fighters
```
GET /api/search?q=jones&limit=10
```
Search fighters by name (partial match).

#### List Fighters
```
GET /api/fighters?page=1&per_page=50&sort_by=total_fights
```
List all fighters with pagination.

## MCP Server (Model Context Protocol)

The MCP server allows LLMs to access fighter statistics via structured tools.

### Installation
No additional dependencies required (uses stdio protocol).

### Run MCP Server
```bash
cd improved_pipeline/fighter_database
python mcp_server.py
```

### Available Tools

1. **get_fighter_stats**
   - Get comprehensive statistics for a fighter
   - Parameters: `fighter_name`, `include_additional` (optional)

2. **compare_fighters**
   - Compare two fighters side-by-side
   - Parameters: `fighter_1`, `fighter_2`

3. **search_fighters**
   - Search for fighters by name
   - Parameters: `query`, `limit` (optional)

4. **get_fighter_finish_stats**
   - Get detailed finish statistics
   - Parameters: `fighter_name`

5. **get_recent_form**
   - Get recent form and streaks
   - Parameters: `fighter_name`, `last_n` (optional)

6. **get_head_to_head**
   - Get head-to-head record
   - Parameters: `fighter_1`, `fighter_2`

### MCP Client Configuration

Add to your MCP client configuration:

```json
{
  "mcpServers": {
    "fighter-database": {
      "command": "python",
      "args": ["D:/Cursor/FightIQ Composer/improved_pipeline/fighter_database/mcp_server.py"],
      "env": {}
    }
  }
}
```

## Example Usage

### REST API
```bash
# Get Jon Jones stats
curl http://localhost:5000/api/fighter/Jon%20Jones

# Compare two fighters
curl "http://localhost:5000/api/fight-comparison?fighter_1=Jon%20Jones&fighter_2=Daniel%20Cormier"

# Search fighters
curl "http://localhost:5000/api/search?q=jones"
```

### MCP (from LLM)
```
Tool: get_fighter_stats
Arguments: {"fighter_name": "Jon Jones", "include_additional": true}
```

## Response Format

### Fighter Stats Response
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
  "additional_stats": {
    "recent_form": {
      "last_n_fights": 5,
      "wins": 4,
      "losses": 1,
      "win_streak": 1,
      "recent_record": "4-1"
    },
    "performance_by_round": {
      "early_finishes": 8,
      "mid_finishes": 2,
      "late_finishes": 2
    }
  }
}
```

## Notes

- All APIs support CORS for web integration
- MCP server uses stdio protocol for LLM integration
- Database path is automatically resolved
- All statistics are calculated from fight history
- Finish statistics are pre-calculated and stored in database
- Additional stats are calculated on-demand for performance

