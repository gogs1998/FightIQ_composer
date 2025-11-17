"""
REST API Server for Fighter Database
Full-featured API with all endpoints
"""
from web_api import FighterWebAPI
from utils.logger import get_logger
logger = get_logger(__name__)
from typing import Dict, List, Optional
import json

try:
    from flask import Flask, jsonify, request
    from flask_cors import CORS
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False
    logger.info("Flask not installed. Install with: pip install flask flask-cors")

class FighterRESTAPI:
    """REST API server for fighter database"""
    
    def __init__(self, db_path: str = 'fighters.db'):
        if not FLASK_AVAILABLE:
            raise ImportError("Flask is required. Install with: pip install flask flask-cors")
        
        self.app = Flask(__name__)
        CORS(self.app)  # Enable CORS for web access
        self.api = FighterWebAPI(db_path)
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup all API routes"""
        
        @self.app.route('/api/health', methods=['GET'])
        def health():
            """Health check endpoint"""
            return jsonify({'status': 'healthy', 'service': 'Fighter Database API'})
        
        @self.app.route('/api/fighter/<name>', methods=['GET'])
        def get_fighter(name):
            """Get fighter stats"""
            include_additional = request.args.get('include_additional', 'true').lower() == 'true'
            fighter = self.api.get_fighter_json(name, include_additional=include_additional)
            if fighter is None:
                return jsonify({'error': 'Fighter not found'}), 404
            return jsonify(fighter)
        
        @self.app.route('/api/fighters', methods=['GET'])
        def list_fighters():
            """List all fighters with pagination"""
            page = int(request.args.get('page', 1))
            per_page = int(request.args.get('per_page', 50))
            search = request.args.get('search', '')
            
            all_fighters = self.api.db.get_all_fighters()
            
            # Filter by search if provided
            if search:
                all_fighters = [f for f in all_fighters if search.lower() in f.name.lower()]
            
            # Paginate
            start = (page - 1) * per_page
            end = start + per_page
            fighters_page = all_fighters[start:end]
            
            results = []
            for fighter in fighters_page:
                results.append({
                    'name': fighter.name,
                    'record': f"{fighter.wins}-{fighter.losses}-{fighter.draws}",
                    'total_fights': fighter.total_fights,
                    'win_percentage': round(fighter.win_pct * 100, 1),
                    'last_fight_date': fighter.last_fight_date
                })
            
            return jsonify({
                'fighters': results,
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': len(all_fighters),
                    'pages': (len(all_fighters) + per_page - 1) // per_page
                }
            })
        
        @self.app.route('/api/fight-comparison', methods=['GET'])
        def get_comparison():
            """Get fight comparison"""
            f1 = request.args.get('fighter_1')
            f2 = request.args.get('fighter_2')
            
            if not f1 or not f2:
                return jsonify({'error': 'Missing fighter_1 or fighter_2 parameter'}), 400
            
            comparison = self.api.get_fight_comparison_json(f1, f2)
            if comparison is None:
                return jsonify({'error': 'One or both fighters not found'}), 404
            
            return jsonify(comparison)
        
        @self.app.route('/api/upcoming-fight', methods=['GET'])
        def get_upcoming_fight():
            """Get pre-fight stats for upcoming fight"""
            f1 = request.args.get('fighter_1')
            f2 = request.args.get('fighter_2')
            event_date = request.args.get('event_date', '')
            event_name = request.args.get('event_name', 'UFC Event')
            
            if not f1 or not f2:
                return jsonify({'error': 'Missing fighter_1 or fighter_2 parameter'}), 400
            
            stats = self.api.get_upcoming_fight_stats(f1, f2, event_date, event_name)
            return jsonify(stats)
        
        @self.app.route('/api/search', methods=['GET'])
        def search():
            """Search fighters"""
            query = request.args.get('q', '')
            limit = int(request.args.get('limit', 10))
            
            if not query:
                return jsonify({'error': 'Missing q parameter'}), 400
            
            results = self.api.search_fighters(query, limit)
            return jsonify({'results': results, 'query': query})
        
        @self.app.route('/api/stats/summary', methods=['GET'])
        def get_stats_summary():
            """Get database statistics summary"""
            all_fighters = self.api.db.get_all_fighters()
            
            return jsonify({
                'total_fighters': len(all_fighters),
                'total_fights': sum(f.total_fights for f in all_fighters) // 2,  # Each fight counted twice
                'average_record': {
                    'wins': sum(f.wins for f in all_fighters) / len(all_fighters) if all_fighters else 0,
                    'losses': sum(f.losses for f in all_fighters) / len(all_fighters) if all_fighters else 0,
                }
            })
    
    def run(self, host: str = '0.0.0.0', port: int = 5000, debug: bool = False):
        """Run the API server"""
        self.app.run(host=host, port=port, debug=debug)

if __name__ == '__main__':
    import sys
    import os
    
    # Set db path
    db_path = os.path.join(os.path.dirname(__file__), 'fighters.db')
    
    api = FighterRESTAPI(db_path)
    logger.info("Starting Fighter Database REST API...")
    logger.info("Endpoints:")
    logger.info("  GET /api/health - Health check")
    logger.info("  GET /api/fighter/<name> - Get fighter stats")
    logger.info("  GET /api/fighters - List fighters (paginated)")
    logger.info("  GET /api/fight-comparison?fighter_1=X&fighter_2=Y - Compare fighters")
    logger.info("  GET /api/upcoming-fight?fighter_1=X&fighter_2=Y - Pre-fight stats")
    logger.info("  GET /api/search?q=query - Search fighters")
    logger.info("  GET /api/stats/summary - Database statistics")
    logger.info("\nServer running on http://localhost:5000")
    api.run(debug=True)



