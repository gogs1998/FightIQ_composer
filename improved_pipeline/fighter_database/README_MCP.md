# MCP Server for Fighter Database

## Overview

The MCP (Model Context Protocol) server provides LLM access to the fighter database, allowing AI assistants to query fighter statistics, compare fighters, and search for fighters.

## Installation

```bash
pip install mcp
```

## Usage

### As MCP Server

Run the server:

```bash
python mcp_server.py
```

The server will communicate via stdio using the MCP protocol.

### Configuration

Add to your MCP client configuration (e.g., Cursor, Claude Desktop):

```json
{
  "mcpServers": {
    "fighter-database": {
      "command": "python",
      "args": ["path/to/mcp_server.py"],
      "cwd": "path/to/fighter_database"
    }
  }
}
```

## Available Tools

### 1. `get_fighter_stats`

Get comprehensive statistics for a fighter.

**Parameters:**
- `fighter_name` (string, required): Full name of the fighter

**Returns:**
- Record (wins, losses, draws)
- Finish statistics (KO/TKO, submission, decision rates)
- Striking stats (SLpM, accuracy, defense)
- Grappling stats (takedowns, submissions)
- Physical attributes (height, reach, weight)
- Recent form (last 5 fights, win streak)
- Performance by round
- Title fight statistics
- Average fight duration

**Example:**
```json
{
  "fighter_name": "Jon Jones"
}
```

### 2. `compare_fighters`

Compare two fighters side-by-side.

**Parameters:**
- `fighter_1` (string, required): Name of first fighter
- `fighter_2` (string, required): Name of second fighter

**Returns:**
- Full stats for both fighters
- Head-to-head comparison
- Advantages in key metrics

**Example:**
```json
{
  "fighter_1": "Sean O'Malley",
  "fighter_2": "Merab Dvalishvili"
}
```

### 3. `search_fighters`

Search for fighters by name (partial match).

**Parameters:**
- `query` (string, required): Search query
- `limit` (integer, optional): Maximum results (default: 10)

**Returns:**
- List of matching fighters with basic stats

**Example:**
```json
{
  "query": "Jones",
  "limit": 5
}
```

## Example LLM Queries

Once configured, you can ask your LLM:

- "What are Jon Jones' finish statistics?"
- "Compare Sean O'Malley and Merab Dvalishvili"
- "Find fighters with 'Silva' in their name"
- "What's Jon Jones' recent form?"
- "How does Jon Jones perform in title fights?"

## Additional Stats Available

The server provides:

1. **Recent Form**: Last 5 fights, win/loss streaks
2. **Performance by Round**: Win rate and finish rate per round
3. **Title Fight Stats**: Performance in championship fights
4. **Weight Class Stats**: Performance by weight class
5. **Fight Duration**: Average rounds, finish rates

## API Endpoints

The same functionality is also available via REST API (see `web_api.py`):

- `GET /api/fighter/<name>` - Get fighter stats
- `GET /api/fight-comparison?fighter_1=X&fighter_2=Y` - Compare fighters
- `GET /api/search?q=query` - Search fighters

## Testing

Test the server without MCP:

```bash
python mcp_server.py
```

This will run example queries and display results.

