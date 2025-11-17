# MCP Server Setup Guide for Cursor

## Quick Start

The MCP server allows Cursor (and other LLMs) to access fighter database statistics directly.

## Step 1: Test the MCP Server

First, let's verify the server works:

```bash
cd improved_pipeline/fighter_database
python mcp_server.py
```

This will run tests and show you the available tools.

## Step 2: Configure in Cursor

### Option A: Using Cursor Settings (Recommended)

1. Open Cursor Settings (Ctrl+, or Cmd+,)
2. Search for "MCP" or "Model Context Protocol"
3. Add a new MCP server configuration:

```json
{
  "mcpServers": {
    "fighter-database": {
      "command": "python",
      "args": [
        "D:\\Cursor\\FightIQ Composer\\improved_pipeline\\fighter_database\\mcp_server.py"
      ],
      "env": {}
    }
  }
}
```

**Important:** Replace the path with your actual absolute path to `mcp_server.py`

### Option B: Manual Configuration File

1. Find Cursor's config file:
   - **Windows**: `%APPDATA%\Cursor\User\globalStorage\mcp.json` or similar
   - **Mac**: `~/Library/Application Support/Cursor/User/globalStorage/mcp.json`
   - **Linux**: `~/.config/Cursor/User/globalStorage/mcp.json`

2. Add the server configuration (create file if it doesn't exist):

```json
{
  "mcpServers": {
    "fighter-database": {
      "command": "python",
      "args": [
        "D:\\Cursor\\FightIQ Composer\\improved_pipeline\\fighter_database\\mcp_server.py"
      ],
      "env": {}
    }
  }
}
```

3. Restart Cursor

## Step 3: Verify It Works

Once configured, you can ask Cursor:

- "Get stats for Jon Jones using the fighter database"
- "Compare Jon Jones and Daniel Cormier"
- "Search for fighters named Jones"
- "What are the database statistics?"

Cursor will automatically use the MCP tools to fetch the data.

## Available Tools

The MCP server provides these tools:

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
   - Get database summary
   - No parameters

## Troubleshooting

### Server Not Found
- Make sure the path to `mcp_server.py` is absolute and correct
- Verify Python is in your PATH

### Import Errors
- Make sure you're in the `fighter_database` directory or Python can find the modules
- Check that `fighters.db` exists in the same directory

### Testing Manually

You can test the server manually:

```python
from mcp_server import MCPServer
import json

server = MCPServer('fighters.db')

# List tools
tools = server.handle_request('tools/list', {})
print(json.dumps(tools, indent=2))

# Get fighter stats
result = server.handle_request('tools/call', {
    'name': 'get_fighter_stats',
    'arguments': {'fighter_name': 'Jon Jones'}
})
print(json.dumps(result, indent=2))
```

## Alternative: Use as Python Module

If MCP doesn't work, you can use the API directly:

```python
from web_api import FighterWebAPI
import json

api = FighterWebAPI('fighters.db')
stats = api.get_fighter_json('Jon Jones', include_additional=True)
print(json.dumps(stats, indent=2))
```

## Next Steps

Once working, you can:
- Ask Cursor to analyze fighters
- Compare fighters for predictions
- Get pre-fight statistics
- Search for fighters

The LLM will automatically use the MCP tools when you ask fighter-related questions!



