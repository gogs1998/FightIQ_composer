"""
Web API for Fighter Database
Provides JSON endpoints for website integration
"""
from fighter_db import FighterDatabase, FighterRecord
from utils.logger import get_logger
logger = get_logger(__name__)
from additional_stats import calculate_all_additional_stats
from typing import Dict, List, Optional
import json
from datetime import datetime
import pandas as pd

class FighterWebAPI:
    """
    Web API for accessing fighter database
    Provides clean JSON responses for website
    """
    
    def __init__(self, db_path: str = 'fighters.db'):
        self.db = FighterDatabase(db_path)
    
    def get_fighter_json(self, name: str, include_additional: bool = True) -> Optional[Dict]:
        """
        Get fighter stats as JSON for web display
        
        Args:
            name: Fighter name
            include_additional: Whether to include additional stats (recent form, etc.)
        
        Returns:
            Dict with fighter stats, or None if not found
        """
        fighter = self.db.get_fighter(name)
        if fighter is None:
            return None
        
        # Get finish stats
        ko_tko_wins = int(fighter.ko_tko_wins) if fighter.ko_tko_wins else 0
        submission_wins = int(fighter.submission_wins) if fighter.submission_wins else 0
        decision_wins = int(fighter.decision_wins) if fighter.decision_wins else 0
        
        result = {
            'name': fighter.name,
            'record': {
                'wins': fighter.wins,
                'losses': fighter.losses,
                'draws': fighter.draws,
                'no_contests': fighter.no_contests,
                'total_fights': fighter.total_fights,
                'win_percentage': round(fighter.win_pct * 100, 1),
                'record_string': f"{fighter.wins}-{fighter.losses}-{fighter.draws}"
            },
            'stats': {
                'takedowns_per_15min': round(fighter.td_avg, 2) if fighter.td_avg else 0.0,
                'strikes_landed_per_min': round(fighter.slpm, 2) if fighter.slpm else 0.0,
                'strike_accuracy': round(fighter.str_acc * 100, 1) if fighter.str_acc else 0.0,
                'strikes_absorbed_per_min': round(fighter.sapm, 2) if fighter.sapm else 0.0,
                'strike_defense': round(fighter.str_def * 100, 1) if fighter.str_def else 0.0,
                'takedown_accuracy': round(fighter.td_acc * 100, 1) if fighter.td_acc else 0.0,
                'takedown_defense': round(fighter.td_def * 100, 1) if fighter.td_def else 0.0,
                'submissions_per_15min': round(fighter.sub_avg, 2) if fighter.sub_avg else 0.0,
            },
            'finish_statistics': {
                'finish_rate': round(float(fighter.finish_rate) * 100, 1) if fighter.finish_rate else 0.0,
                'ko_tko_wins': ko_tko_wins,
                'submission_wins': submission_wins,
                'decision_wins': decision_wins,
                'ko_tko_rate': round(float(fighter.ko_tko_rate) * 100, 1) if fighter.ko_tko_rate else 0.0,
                'submission_rate': round(float(fighter.submission_rate) * 100, 1) if fighter.submission_rate else 0.0,
                'decision_rate': round(float(fighter.decision_rate) * 100, 1) if fighter.decision_rate else 0.0,
                'ko_tko_losses': int(fighter.ko_tko_losses) if fighter.ko_tko_losses else 0,
                'submission_losses': int(fighter.submission_losses) if fighter.submission_losses else 0,
                'decision_losses': int(fighter.decision_losses) if fighter.decision_losses else 0,
            },
            'physical': {
                'height_cm': fighter.height_cm,
                'height_ft': round(fighter.height_cm / 30.48, 1) if fighter.height_cm else None,
                'reach_cm': fighter.reach_cm,
                'reach_inches': round(fighter.reach_cm / 2.54, 1) if fighter.reach_cm else None,
                'weight_lbs': fighter.weight_lbs,
                'stance': fighter.stance,
            },
            'metadata': {
                'date_of_birth': fighter.dob,
                'last_fight_date': fighter.last_fight_date,
                'last_updated': fighter.last_updated,
            }
        }
        
        # Add additional stats if requested
        if include_additional:
            try:
                # Try to load raw data for weight class stats
                try:
                    import sys
                    import os
                    import config
                    current_dir = os.path.dirname(os.path.abspath(__file__))
                    parent_dir = os.path.dirname(current_dir)
                    root_dir = os.path.dirname(parent_dir)
                    data_path = os.path.join(root_dir, 'UFC_full_data_silver.csv')
                    raw_data = pd.read_csv(data_path)
                    additional = calculate_all_additional_stats(name, self.db.db_path, raw_data)
                except (FileNotFoundError, IOError, pd.errors.EmptyDataError):
                    additional = calculate_all_additional_stats(name, self.db.db_path)
                result['additional_stats'] = additional
            except Exception as e:
                result['additional_stats'] = {'error': str(e)}
        
        return result
    
    def get_fight_comparison_json(self, fighter_1: str, fighter_2: str) -> Optional[Dict]:
        """
        Get comparison between two fighters for pre-fight display
        
        Returns:
            Dict with comparison stats, or None if fighters not found
        """
        f1 = self.db.get_fighter(fighter_1)
        f2 = self.db.get_fighter(fighter_2)
        
        if f1 is None or f2 is None:
            return None
        
        return {
            'fighter_1': self.get_fighter_json(fighter_1),
            'fighter_2': self.get_fighter_json(fighter_2),
            'comparison': {
                'win_percentage': {
                    'fighter_1': round(f1.win_pct * 100, 1),
                    'fighter_2': round(f2.win_pct * 100, 1),
                    'advantage': fighter_1 if f1.win_pct > f2.win_pct else fighter_2,
                    'difference': round(abs(f1.win_pct - f2.win_pct) * 100, 1),
                },
                'takedowns': {
                    'fighter_1': round(f1.td_avg, 2) if f1.td_avg else 0.0,
                    'fighter_2': round(f2.td_avg, 2) if f2.td_avg else 0.0,
                    'advantage': fighter_1 if (f1.td_avg or 0) > (f2.td_avg or 0) else fighter_2,
                    'difference': round(abs((f1.td_avg or 0) - (f2.td_avg or 0)), 2),
                },
                'striking_volume': {
                    'fighter_1': round(f1.slpm, 2) if f1.slpm else 0.0,
                    'fighter_2': round(f2.slpm, 2) if f2.slpm else 0.0,
                    'advantage': fighter_1 if (f1.slpm or 0) > (f2.slpm or 0) else fighter_2,
                    'difference': round(abs((f1.slpm or 0) - (f2.slpm or 0)), 2),
                },
                'strike_accuracy': {
                    'fighter_1': round(f1.str_acc * 100, 1) if f1.str_acc else 0.0,
                    'fighter_2': round(f2.str_acc * 100, 1) if f2.str_acc else 0.0,
                    'advantage': fighter_1 if (f1.str_acc or 0) > (f2.str_acc or 0) else fighter_2,
                    'difference': round(abs((f1.str_acc or 0) - (f2.str_acc or 0)) * 100, 1),
                },
                'experience': {
                    'fighter_1': f1.total_fights,
                    'fighter_2': f2.total_fights,
                    'advantage': fighter_1 if f1.total_fights > f2.total_fights else fighter_2,
                    'difference': abs(f1.total_fights - f2.total_fights),
                },
                'height': {
                    'fighter_1': f1.height_cm,
                    'fighter_2': f2.height_cm,
                    'advantage': fighter_1 if (f1.height_cm or 0) > (f2.height_cm or 0) else fighter_2,
                    'difference_cm': abs((f1.height_cm or 0) - (f2.height_cm or 0)),
                },
                'reach': {
                    'fighter_1': f1.reach_cm,
                    'fighter_2': f2.reach_cm,
                    'advantage': fighter_1 if (f1.reach_cm or 0) > (f2.reach_cm or 0) else fighter_2,
                    'difference_cm': abs((f1.reach_cm or 0) - (f2.reach_cm or 0)),
                },
            },
            'head_to_head': self._get_head_to_head(fighter_1, fighter_2),
        }
    
    def _get_head_to_head(self, fighter_1: str, fighter_2: str) -> Dict:
        """Get head-to-head record"""
        import sqlite3
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT event_date, event_name, winner, method, round
            FROM fight_history
            WHERE (fighter_1 = ? AND fighter_2 = ?) OR (fighter_1 = ? AND fighter_2 = ?)
            ORDER BY event_date DESC
        ''', (fighter_1, fighter_2, fighter_2, fighter_1))
        
        fights = cursor.fetchall()
        conn.close()
        
        f1_wins = 0
        f2_wins = 0
        
        fight_history = []
        for event_date, event_name, winner, method, round_num in fights:
            if winner == fighter_1:
                f1_wins += 1
            elif winner == fighter_2:
                f2_wins += 1
            
            fight_history.append({
                'date': event_date,
                'event': event_name,
                'winner': winner,
                'method': method,
                'round': round_num,
            })
        
        return {
            'total_fights': len(fights),
            'fighter_1_wins': f1_wins,
            'fighter_2_wins': f2_wins,
            'history': fight_history,
        }
    
    def get_upcoming_fight_stats(self, fighter_1: str, fighter_2: str, 
                                 event_date: str, event_name: str) -> Dict:
        """
        Get pre-fight stats for an upcoming fight
        
        Perfect for website display before the fight
        """
        comparison = self.get_fight_comparison_json(fighter_1, fighter_2)
        
        if comparison is None:
            return {'error': 'One or both fighters not found'}
        
        return {
            'event': {
                'name': event_name,
                'date': event_date,
            },
            **comparison,
            'data_quality': {
                'last_updated': max(
                    comparison['fighter_1']['metadata']['last_updated'],
                    comparison['fighter_2']['metadata']['last_updated']
                ),
                'f1_last_fight': comparison['fighter_1']['metadata']['last_fight_date'],
                'f2_last_fight': comparison['fighter_2']['metadata']['last_fight_date'],
            }
        }
    
    def search_fighters(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search fighters by name
        
        Returns:
            List of fighter summaries
        """
        import sqlite3
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT name, wins, losses, draws, total_fights, win_pct, last_fight_date
            FROM fighters
            WHERE name LIKE ?
            ORDER BY total_fights DESC
            LIMIT ?
        ''', (f'%{query}%', limit))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'name': row[0],
                'record': f"{row[1]}-{row[2]}-{row[3]}",
                'total_fights': row[4],
                'win_percentage': round(row[5] * 100, 1),
                'last_fight': row[6],
            })
        
        conn.close()
        return results

# Flask/API example
def create_flask_app():
    """Create Flask app for web API"""
    try:
        from flask import Flask, jsonify, request
    except ImportError:
        logger.info("Flask not installed. Install with: pip install flask")
        return None
    
    app = Flask(__name__)
    api = FighterWebAPI()
    
    @app.route('/api/fighter/<name>')
    def get_fighter(name):
        """Get fighter stats"""
        fighter = api.get_fighter_json(name)
        if fighter is None:
            return jsonify({'error': 'Fighter not found'}), 404
        return jsonify(fighter)
    
    @app.route('/api/fight-comparison')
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
    
    @app.route('/api/upcoming-fight')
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
    
    @app.route('/api/search')
    def search():
        """Search fighters"""
        query = request.args.get('q', '')
        limit = int(request.args.get('limit', 10))
        
        results = api.search_fighters(query, limit)
        return jsonify({'results': results})
    
    return app

if __name__ == '__main__':
    # Example usage
    api = FighterWebAPI()
    
    # Get fighter stats
    logger.info("Sean O'Malley stats:")
    logger.info(json.dumps(api.get_fighter_json('Sean O\'Malley'), indent=2))
    
    # Get comparison
    logger.info("\n\nO'Malley vs Merab comparison:")
    logger.info(json.dumps(api.get_fight_comparison_json('Sean O\'Malley', 'Merab Dvalishvili'), indent=2))

