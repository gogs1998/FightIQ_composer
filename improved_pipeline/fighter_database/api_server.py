"""
REST API Server for Fighter Database
Provides HTTP endpoints for accessing fighter statistics
"""
from flask import Flask, jsonify, request
from utils.logger import get_logger
logger = get_logger(__name__)
from flask_cors import CORS
from web_api import FighterWebAPI
from additional_stats import calculate_all_additional_stats
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for web access

# Initialize API
db_path = os.path.join(os.path.dirname(__file__), 'fighters.db')
api = FighterWebAPI(db_path)

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'fighter-database-api'})

@app.route('/api/fighter/<name>', methods=['GET'])
def get_fighter(name):
    """Get fighter stats"""
    include_additional = request.args.get('include_additional', 'true').lower() == 'true'
    fighter = api.get_fighter_json(name, include_additional=include_additional)
    if fighter is None:
        return jsonify({'error': 'Fighter not found'}), 404
    return jsonify(fighter)

@app.route('/api/fighter/<name>/finish-stats', methods=['GET'])
def get_finish_stats(name):
    """Get finish statistics for a fighter"""
    fighter = api.db.get_fighter(name)
    if fighter is None:
        return jsonify({'error': 'Fighter not found'}), 404
    
    return jsonify({
        'fighter': name,
        'finish_rate': round(float(fighter.finish_rate) * 100, 1) if fighter.finish_rate else 0.0,
        'ko_tko_wins': int(fighter.ko_tko_wins) if fighter.ko_tko_wins else 0,
        'submission_wins': int(fighter.submission_wins) if fighter.submission_wins else 0,
        'decision_wins': int(fighter.decision_wins) if fighter.decision_wins else 0,
        'ko_tko_rate': round(float(fighter.ko_tko_rate) * 100, 1) if fighter.ko_tko_rate else 0.0,
        'submission_rate': round(float(fighter.submission_rate) * 100, 1) if fighter.submission_rate else 0.0,
        'decision_rate': round(float(fighter.decision_rate) * 100, 1) if fighter.decision_rate else 0.0,
        'losses_by_method': {
            'ko_tko': int(fighter.ko_tko_losses) if fighter.ko_tko_losses else 0,
            'submission': int(fighter.submission_losses) if fighter.submission_losses else 0,
            'decision': int(fighter.decision_losses) if fighter.decision_losses else 0,
        }
    })

@app.route('/api/fighter/<name>/recent-form', methods=['GET'])
def get_recent_form(name):
    """Get recent form for a fighter"""
    last_n = int(request.args.get('last_n', 5))
    from additional_stats import calculate_recent_form
    result = calculate_recent_form(name, db_path, last_n)
    return jsonify(result)

@app.route('/api/fighter/<name>/additional-stats', methods=['GET'])
def get_additional_stats(name):
    """Get all additional statistics for a fighter"""
    result = calculate_all_additional_stats(name, db_path)
    return jsonify(result)

@app.route('/api/fight-comparison', methods=['GET'])
def get_comparison():
    """Get fight comparison"""
    f1 = request.args.get('fighter_1')
    f2 = request.args.get('fighter_2')
    
    if not f1 or not f2:
        return jsonify({'error': 'Missing fighter_1 or fighter_2 parameter'}), 400
    
    comparison = api.get_fight_comparison_json(f1, f2)
    if comparison is None:
        return jsonify({'error': 'One or both fighters not found'}), 404
    
    return jsonify(comparison)

@app.route('/api/upcoming-fight', methods=['GET'])
def get_upcoming_fight():
    """Get pre-fight stats for upcoming fight"""
    f1 = request.args.get('fighter_1')
    f2 = request.args.get('fighter_2')
    event_date = request.args.get('event_date')
    event_name = request.args.get('event_name', 'UFC Event')
    
    if not f1 or not f2:
        return jsonify({'error': 'Missing fighter_1 or fighter_2 parameter'}), 400
    
    stats = api.get_upcoming_fight_stats(f1, f2, event_date or '', event_name)
    return jsonify(stats)

@app.route('/api/search', methods=['GET'])
def search():
    """Search fighters"""
    query = request.args.get('q', '')
    limit = int(request.args.get('limit', 10))
    
    if not query:
        return jsonify({'error': 'Missing query parameter'}), 400
    
    results = api.search_fighters(query, limit)
    return jsonify({'results': results})

@app.route('/api/fighters', methods=['GET'])
def list_fighters():
    """List all fighters (paginated)"""
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 50))
    sort_by = request.args.get('sort_by', 'total_fights')  # total_fights, win_pct, name
    
    import sqlite3
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    offset = (page - 1) * per_page
    
    valid_sorts = {'total_fights': 'total_fights DESC', 'win_pct': 'win_pct DESC', 'name': 'name ASC'}
    order_by = valid_sorts.get(sort_by, 'total_fights DESC')
    
    cursor.execute(f'''
        SELECT name, wins, losses, draws, total_fights, win_pct, last_fight_date
        FROM fighters
        ORDER BY {order_by}
        LIMIT ? OFFSET ?
    ''', (per_page, offset))
    
    fighters = []
    for row in cursor.fetchall():
        fighters.append({
            'name': row[0],
            'record': f"{row[1]}-{row[2]}-{row[3]}",
            'total_fights': row[4],
            'win_percentage': round(row[5] * 100, 1),
            'last_fight': row[6],
        })
    
    cursor.execute('SELECT COUNT(*) FROM fighters')
    total = cursor.fetchone()[0]
    conn.close()
    
    return jsonify({
        'fighters': fighters,
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': total,
            'pages': (total + per_page - 1) // per_page
        }
    })

if __name__ == '__main__':
    logger.info("Starting Fighter Database API Server...")
    logger.info("API endpoints:")
    logger.info("  GET /api/health - Health check")
    logger.info("  GET /api/fighter/<name> - Get fighter stats")
    logger.info("  GET /api/fighter/<name>/finish-stats - Get finish statistics")
    logger.info("  GET /api/fighter/<name>/recent-form - Get recent form")
    logger.info("  GET /api/fighter/<name>/additional-stats - Get additional stats")
    logger.info("  GET /api/fight-comparison?fighter_1=X&fighter_2=Y - Compare fighters")
    logger.info("  GET /api/search?q=query - Search fighters")
    logger.info("  GET /api/fighters?page=1&per_page=50 - List fighters")
    logger.info("\nServer running on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)

