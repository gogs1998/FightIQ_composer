"""
MCP Server for Fighter Database
Model Context Protocol server for LLM access
"""
import json
from utils.logger import get_logger
logger = get_logger(__name__)
import sys
import os
from typing import Any, Dict, List, Optional
from web_api import FighterWebAPI

# MCP protocol implementation
class MCPServer:
    """MCP Server for Fighter Database"""
    
    def __init__(self, db_path: str = 'fighters.db'):
        self.api = FighterWebAPI(db_path)
        self.setup_tools()
    
    def setup_tools(self):
        """Setup MCP tools"""
        self.tools = {
            'get_fighter_stats': {
                'name': 'get_fighter_stats',
                'description': 'Get comprehensive stats for a fighter including record, finish statistics, recent form, and performance metrics',
                'inputSchema': {
                    'type': 'object',
                    'properties': {
                        'fighter_name': {
                            'type': 'string',
                            'description': 'Name of the fighter'
                        },
                        'include_additional': {
                            'type': 'boolean',
                            'description': 'Whether to include additional stats like recent form, performance by round, etc.',
                            'default': True
                        }
                    },
                    'required': ['fighter_name']
                }
            },
            'compare_fighters': {
                'name': 'compare_fighters',
                'description': 'Compare two fighters head-to-head with detailed statistics',
                'inputSchema': {
                    'type': 'object',
                    'properties': {
                        'fighter_1': {
                            'type': 'string',
                            'description': 'Name of first fighter'
                        },
                        'fighter_2': {
                            'type': 'string',
                            'description': 'Name of second fighter'
                        }
                    },
                    'required': ['fighter_1', 'fighter_2']
                }
            },
            'search_fighters': {
                'name': 'search_fighters',
                'description': 'Search for fighters by name',
                'inputSchema': {
                    'type': 'object',
                    'properties': {
                        'query': {
                            'type': 'string',
                            'description': 'Search query (fighter name or partial name)'
                        },
                        'limit': {
                            'type': 'integer',
                            'description': 'Maximum number of results',
                            'default': 10
                        }
                    },
                    'required': ['query']
                }
            },
            'get_upcoming_fight_stats': {
                'name': 'get_upcoming_fight_stats',
                'description': 'Get pre-fight statistics for an upcoming fight between two fighters',
                'inputSchema': {
                    'type': 'object',
                    'properties': {
                        'fighter_1': {
                            'type': 'string',
                            'description': 'Name of first fighter'
                        },
                        'fighter_2': {
                            'type': 'string',
                            'description': 'Name of second fighter'
                        },
                        'event_date': {
                            'type': 'string',
                            'description': 'Event date (YYYY-MM-DD)',
                            'default': ''
                        },
                        'event_name': {
                            'type': 'string',
                            'description': 'Event name',
                            'default': 'UFC Event'
                        }
                    },
                    'required': ['fighter_1', 'fighter_2']
                }
            },
            'get_database_stats': {
                'name': 'get_database_stats',
                'description': 'Get summary statistics about the fighter database',
                'inputSchema': {
                    'type': 'object',
                    'properties': {}
                }
            }
        }
    
    def handle_request(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle MCP request"""
        try:
            if method == 'tools/list':
                return {
                    'tools': list(self.tools.values())
                }
            
            elif method == 'tools/call':
                tool_name = params.get('name')
                arguments = params.get('arguments', {})
                
                if tool_name == 'get_fighter_stats':
                    fighter_name = arguments.get('fighter_name')
                    include_additional = arguments.get('include_additional', True)
                    result = self.api.get_fighter_json(fighter_name, include_additional=include_additional)
                    if result is None:
                        return {
                            'content': [{
                                'type': 'text',
                                'text': f'Fighter "{fighter_name}" not found in database'
                            }],
                            'isError': True
                        }
                    return {
                        'content': [{
                            'type': 'text',
                            'text': json.dumps(result, indent=2)
                        }]
                    }
                
                elif tool_name == 'compare_fighters':
                    fighter_1 = arguments.get('fighter_1')
                    fighter_2 = arguments.get('fighter_2')
                    result = self.api.get_fight_comparison_json(fighter_1, fighter_2)
                    if result is None:
                        return {
                            'content': [{
                                'type': 'text',
                                'text': f'One or both fighters not found: {fighter_1}, {fighter_2}'
                            }],
                            'isError': True
                        }
                    return {
                        'content': [{
                            'type': 'text',
                            'text': json.dumps(result, indent=2)
                        }]
                    }
                
                elif tool_name == 'search_fighters':
                    query = arguments.get('query')
                    limit = arguments.get('limit', 10)
                    results = self.api.search_fighters(query, limit)
                    return {
                        'content': [{
                            'type': 'text',
                            'text': json.dumps({'results': results, 'query': query}, indent=2)
                        }]
                    }
                
                elif tool_name == 'get_upcoming_fight_stats':
                    fighter_1 = arguments.get('fighter_1')
                    fighter_2 = arguments.get('fighter_2')
                    event_date = arguments.get('event_date', '')
                    event_name = arguments.get('event_name', 'UFC Event')
                    result = self.api.get_upcoming_fight_stats(fighter_1, fighter_2, event_date, event_name)
                    return {
                        'content': [{
                            'type': 'text',
                            'text': json.dumps(result, indent=2)
                        }]
                    }
                
                elif tool_name == 'get_database_stats':
                    all_fighters = self.api.db.get_all_fighters()
                    stats = {
                        'total_fighters': len(all_fighters),
                        'total_fights': sum(f.total_fights for f in all_fighters) // 2,
                        'average_record': {
                            'wins': sum(f.wins for f in all_fighters) / len(all_fighters) if all_fighters else 0,
                            'losses': sum(f.losses for f in all_fighters) / len(all_fighters) if all_fighters else 0,
                        }
                    }
                    return {
                        'content': [{
                            'type': 'text',
                            'text': json.dumps(stats, indent=2)
                        }]
                    }
                
                else:
                    return {
                        'content': [{
                            'type': 'text',
                            'text': f'Unknown tool: {tool_name}'
                        }],
                        'isError': True
                    }
            
            else:
                return {
                    'content': [{
                        'type': 'text',
                        'text': f'Unknown method: {method}'
                    }],
                    'isError': True
                }
        
        except Exception as e:
            return {
                'content': [{
                    'type': 'text',
                    'text': f'Error: {str(e)}'
                }],
                'isError': True
            }

def main():
    """Main entry point for MCP server"""
    import sys
    
    # Set db path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(current_dir, 'fighters.db')
    
    server = MCPServer(db_path)
    
    # Read from stdin, write to stdout (MCP protocol)
    for line in sys.stdin:
        try:
            request = json.loads(line.strip())
            method = request.get('method')
            params = request.get('params', {})
            
            response = server.handle_request(method, params)
            
            # Send response
            logger.info(json.dumps({
                'jsonrpc': '2.0',
                'id': request.get('id'),
                'result': response
            }))
            sys.stdout.flush()
        
        except json.JSONDecodeError:
            continue
        except Exception as e:
            logger.info(json.dumps({
                'jsonrpc': '2.0',
                'id': request.get('id') if 'request' in locals() else None,
                'error': {
                    'code': -32603,
                    'message': str(e)
                }
            }))
            sys.stdout.flush()

if __name__ == '__main__':
    # For testing
    server = MCPServer('fighters.db')
    
    # Test tools/list
    logger.info("Testing tools/list:")
    logger.info(json.dumps(server.handle_request('tools/list', {}), indent=2))
    
    # Test get_fighter_stats
    logger.info("\n\nTesting get_fighter_stats:")
    logger.info(json.dumps(server.handle_request('tools/call', {
        'name': 'get_fighter_stats',
        'arguments': {'fighter_name': 'Jon Jones', 'include_additional': True}
    }), indent=2))
