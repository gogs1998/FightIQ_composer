# MCP Server Usage Guide

## What is MCP?

Model Context Protocol (MCP) allows LLMs like Claude and GPT to access your fighter database through a standardized interface. Users can chat naturally about fighters and get real-time stats.

## Setup Instructions

### 1. Install Dependencies

```bash
pip install mcp
```

### 2. Configure MCP Server

The MCP server is already set up at `fighter_database/mcp_server.py`. It exposes:
- `get_fighter` - Get fighter stats
- `get_all_fighters` - List all fighters
- `compare_fighters` - Compare two fighters
- `search_fighters` - Search fighters by name

### 3. Connect to Claude Desktop

#### Option A: Claude Desktop (Recommended)

1. Open Claude Desktop settings
2. Add MCP server configuration:

```json
{
  "mcpServers": {
    "fightiq": {
      "command": "python",
      "args": [
        "D:/Cursor/FightIQ Composer/improved_pipeline/fighter_database/mcp_server.py"
      ],
      "env": {
        "DB_PATH": "D:/Cursor/FightIQ Composer/improved_pipeline/fighter_database/fighters.db"
      }
    }
  }
}
```

3. Restart Claude Desktop
4. Start chatting: "Who's Jon Jones?"

#### Option B: Cursor/VS Code

1. Install MCP extension
2. Configure in settings.json:

```json
{
  "mcp.servers": {
    "fightiq": {
      "command": "python",
      "args": ["path/to/mcp_server.py"],
      "env": {
        "DB_PATH": "path/to/fighters.db"
      }
    }
  }
}
```

### 4. Test Connection

In Claude/GPT, try:
- "What's Jon Jones' record?"
- "Compare Sean O'Malley and Merab Dvalishvili"
- "Who has the highest finish rate?"
- "Show me all lightweight fighters"

## Example Conversations

### Basic Stats Query
**User:** "What's Jon Jones' finish rate?"
**LLM:** *[Uses MCP tool to fetch stats]* Jon Jones has a finish rate of 86.7% with 26 finishes out of 30 total fights...

### Fighter Comparison
**User:** "Who's better, Jon Jones or Daniel Cormier?"
**LLM:** *[Fetches both fighters, compares stats]* Based on their records, Jon Jones has a 90.3% win rate vs Cormier's 85.7%...

### Prediction Query
**User:** "What's the model's prediction for JDM vs Makhachev?"
**LLM:** *[Fetches fighter stats, calls prediction API]* The model predicts JDM with 94.7% confidence...

## Advanced Usage

### Custom Queries
The MCP server can be extended with custom tools:
- Betting recommendations
- Historical fight analysis
- Trend analysis
- Performance metrics

### Integration with Website
The same MCP server can power:
- Website chat widget
- API endpoints
- Real-time stats updates

## Troubleshooting

### Server Won't Start
- Check Python path is correct
- Verify database file exists
- Check environment variables

### No Response from LLM
- Verify MCP server is running
- Check server logs
- Test database connection directly

### Missing Data
- Ensure database is populated
- Run `populate_from_dataset.py` if needed
- Check fighter name spelling

## Next Steps

1. **Enhance MCP Server**: Add more tools (predictions, betting analysis)
2. **Add Streaming**: Real-time responses for better UX
3. **Add Caching**: Faster responses for common queries
4. **Add Authentication**: Secure access for API users

