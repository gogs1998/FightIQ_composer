"""
Calculate additional fighter statistics
Recent form, performance by context, etc.
"""
import sqlite3
import pandas as pd
from typing import Dict, Optional
from datetime import datetime, timedelta

def _load_raw_data():
    """Load raw data with proper path resolution"""
    import sys
    import os
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    root_dir = os.path.dirname(parent_dir)
    data_path = os.path.join(root_dir, 'UFC_full_data_silver.csv')
    raw_data = pd.read_csv(data_path)
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    return raw_data

def calculate_recent_form(fighter_name: str, db_path: str, raw_data: Optional[pd.DataFrame] = None) -> Dict:
    """Calculate recent form (last 5 fights, win streak, etc.)"""
    if raw_data is None:
        raw_data = _load_raw_data()
    
    # Get fighter's fights sorted by date
    fighter_fights = raw_data[
        ((raw_data['f_1_name'] == fighter_name) | (raw_data['f_2_name'] == fighter_name))
    ].sort_values('event_date', ascending=False)
    
    if len(fighter_fights) == 0:
        return {
            'last_5_fights': [],
            'win_streak': 0,
            'loss_streak': 0,
            'recent_form': 'N/A',
            'last_5_record': '0-0-0'
        }
    
    # Get last 5 fights
    last_5 = fighter_fights.head(5)
    last_5_results = []
    
    for _, fight in last_5.iterrows():
        was_f1 = fight['f_1_name'] == fighter_name
        winner = fight.get('winner')
        result = fight.get('result', 'Unknown')
        opponent = fight['f_2_name'] if was_f1 else fight['f_1_name']
        event_date = fight['event_date']
        
        if pd.isna(winner):
            outcome = 'NC'
        elif winner == fighter_name:
            outcome = 'W'
        else:
            outcome = 'L'
        
        last_5_results.append({
            'date': event_date.strftime('%Y-%m-%d') if isinstance(event_date, pd.Timestamp) else str(event_date),
            'opponent': opponent,
            'outcome': outcome,
            'method': result if not pd.isna(result) else 'Unknown'
        })
    
    # Calculate streaks
    win_streak = 0
    loss_streak = 0
    
    for _, fight in fighter_fights.iterrows():
        winner = fight.get('winner')
        if pd.isna(winner):
            break
        if winner == fighter_name:
            if loss_streak > 0:
                break
            win_streak += 1
        else:
            if win_streak > 0:
                break
            loss_streak += 1
    
    # Last 5 record
    wins = sum(1 for r in last_5_results if r['outcome'] == 'W')
    losses = sum(1 for r in last_5_results if r['outcome'] == 'L')
    draws = sum(1 for r in last_5_results if r['outcome'] == 'D')
    
    return {
        'last_5_fights': last_5_results,
        'win_streak': win_streak,
        'loss_streak': loss_streak,
        'recent_form': f"{wins}W-{losses}L-{draws}D",
        'last_5_record': f"{wins}-{losses}-{draws}"
    }

def calculate_performance_by_round(fighter_name: str, db_path: str, raw_data: Optional[pd.DataFrame] = None) -> Dict:
    """Calculate finish rate by round"""
    if raw_data is None:
        raw_data = _load_raw_data()
    
    fighter_fights = raw_data[
        ((raw_data['f_1_name'] == fighter_name) | (raw_data['f_2_name'] == fighter_name))
    ]
    
    round_finishes = {1: {'wins': 0, 'losses': 0}, 2: {'wins': 0, 'losses': 0}, 
                      3: {'wins': 0, 'losses': 0}, 4: {'wins': 0, 'losses': 0}, 
                      5: {'wins': 0, 'losses': 0}}
    
    for _, fight in fighter_fights.iterrows():
        winner = fight.get('winner')
        finish_round = fight.get('finish_round')
        result = str(fight.get('result', '')).lower()
        
        if pd.isna(winner) or pd.isna(finish_round) or 'decision' in result:
            continue
        
        round_num = int(finish_round) if finish_round <= 5 else 5
        if winner == fighter_name:
            round_finishes[round_num]['wins'] += 1
        else:
            round_finishes[round_num]['losses'] += 1
    
    return {
        'finishes_by_round': round_finishes,
        'most_common_finish_round': max(round_finishes.items(), 
                                        key=lambda x: x[1]['wins'] + x[1]['losses'])[0] 
                                    if any(r['wins'] + r['losses'] > 0 for r in round_finishes.values()) else None
    }

def calculate_title_fight_performance(fighter_name: str, db_path: str, raw_data: Optional[pd.DataFrame] = None) -> Dict:
    """Calculate performance in title fights"""
    if raw_data is None:
        raw_data = _load_raw_data()
    
    fighter_fights = raw_data[
        ((raw_data['f_1_name'] == fighter_name) | (raw_data['f_2_name'] == fighter_name))
    ]
    
    title_fights = fighter_fights[fighter_fights.get('title_fight', pd.Series([False] * len(fighter_fights))) == True]
    
    if len(title_fights) == 0:
        return {
            'title_fights': 0,
            'title_wins': 0,
            'title_losses': 0,
            'title_win_rate': 0.0
        }
    
    wins = sum(1 for _, fight in title_fights.iterrows() if fight.get('winner') == fighter_name)
    losses = len(title_fights) - wins
    
    return {
        'title_fights': len(title_fights),
        'title_wins': wins,
        'title_losses': losses,
        'title_win_rate': wins / len(title_fights) if len(title_fights) > 0 else 0.0
    }

def calculate_weight_class_performance(fighter_name: str, db_path: str, raw_data: Optional[pd.DataFrame] = None) -> Dict:
    """Calculate performance by weight class"""
    if raw_data is None:
        raw_data = _load_raw_data()
    
    fighter_fights = raw_data[
        ((raw_data['f_1_name'] == fighter_name) | (raw_data['f_2_name'] == fighter_name))
    ]
    
    weight_class_stats = {}
    
    for _, fight in fighter_fights.iterrows():
        weight_class = fight.get('weight_class', 'Unknown')
        if pd.isna(weight_class):
            weight_class = 'Unknown'
        
        if weight_class not in weight_class_stats:
            weight_class_stats[weight_class] = {'wins': 0, 'losses': 0, 'draws': 0}
        
        winner = fight.get('winner')
        if pd.isna(winner):
            weight_class_stats[weight_class]['draws'] += 1
        elif winner == fighter_name:
            weight_class_stats[weight_class]['wins'] += 1
        else:
            weight_class_stats[weight_class]['losses'] += 1
    
    # Calculate win rates
    for wc in weight_class_stats:
        total = sum(weight_class_stats[wc].values())
        weight_class_stats[wc]['win_rate'] = weight_class_stats[wc]['wins'] / total if total > 0 else 0.0
        weight_class_stats[wc]['total_fights'] = total
    
    return {
        'by_weight_class': weight_class_stats,
        'primary_weight_class': max(weight_class_stats.items(), 
                                   key=lambda x: x[1]['total_fights'])[0] 
                              if weight_class_stats else None
    }

def calculate_ranked_opponent_performance(fighter_name: str, db_path: str, raw_data: Optional[pd.DataFrame] = None) -> Dict:
    """Calculate performance against ranked vs unranked opponents"""
    if raw_data is None:
        raw_data = _load_raw_data()
    
    fighter_fights = raw_data[
        ((raw_data['f_1_name'] == fighter_name) | (raw_data['f_2_name'] == fighter_name))
    ]
    
    ranked_stats = {'wins': 0, 'losses': 0, 'total': 0}
    unranked_stats = {'wins': 0, 'losses': 0, 'total': 0}
    
    for _, fight in fighter_fights.iterrows():
        was_f1 = fight['f_1_name'] == fighter_name
        opponent_ranked = pd.notna(fight['f_2_ranking'] if was_f1 else fight['f_1_ranking'])
        winner = fight.get('winner')
        
        if pd.isna(winner):
            continue
        
        if opponent_ranked:
            ranked_stats['total'] += 1
            if winner == fighter_name:
                ranked_stats['wins'] += 1
            else:
                ranked_stats['losses'] += 1
        else:
            unranked_stats['total'] += 1
            if winner == fighter_name:
                unranked_stats['wins'] += 1
            else:
                unranked_stats['losses'] += 1
    
    return {
        'vs_ranked': {
            **ranked_stats,
            'win_rate': ranked_stats['wins'] / ranked_stats['total'] if ranked_stats['total'] > 0 else 0.0
        },
        'vs_unranked': {
            **unranked_stats,
            'win_rate': unranked_stats['wins'] / unranked_stats['total'] if unranked_stats['total'] > 0 else 0.0
        }
    }

def calculate_average_fight_time(fighter_name: str, db_path: str, raw_data: Optional[pd.DataFrame] = None) -> Dict:
    """Calculate average fight time"""
    if raw_data is None:
        raw_data = _load_raw_data()
    
    fighter_fights = raw_data[
        ((raw_data['f_1_name'] == fighter_name) | (raw_data['f_2_name'] == fighter_name))
    ]
    
    finish_times = []
    finish_rounds = []
    
    for _, fight in fighter_fights.iterrows():
        finish_round = fight.get('finish_round')
        finish_time = fight.get('finish_time')
        result = str(fight.get('result', '')).lower()
        
        if 'decision' in result:
            # Decision = full fight time
            num_rounds = fight.get('num_rounds', 3)
            finish_rounds.append(num_rounds)
            finish_times.append(num_rounds * 5.0)  # 5 minutes per round
        elif pd.notna(finish_round) and pd.notna(finish_time):
            try:
                # Parse time like "1:23" or "4:58"
                if ':' in str(finish_time):
                    minutes, seconds = map(float, str(finish_time).split(':'))
                    total_minutes = (finish_round - 1) * 5.0 + minutes + seconds / 60.0
                    finish_times.append(total_minutes)
                    finish_rounds.append(int(finish_round))
            except (ValueError, TypeError, AttributeError):
                pass
    
    return {
        'average_fight_time_minutes': sum(finish_times) / len(finish_times) if finish_times else None,
        'average_finish_round': sum(finish_rounds) / len(finish_rounds) if finish_rounds else None,
        'total_finished_fights': len(finish_times)
    }

def calculate_all_additional_stats(fighter_name: str, db_path: str, raw_data: Optional[pd.DataFrame] = None) -> Dict:
    """Calculate all additional statistics"""
    return {
        'recent_form': calculate_recent_form(fighter_name, db_path, raw_data),
        'performance_by_round': calculate_performance_by_round(fighter_name, db_path, raw_data),
        'title_fight_performance': calculate_title_fight_performance(fighter_name, db_path, raw_data),
        'weight_class_performance': calculate_weight_class_performance(fighter_name, db_path, raw_data),
        'ranked_opponent_performance': calculate_ranked_opponent_performance(fighter_name, db_path, raw_data),
        'average_fight_time': calculate_average_fight_time(fighter_name, db_path, raw_data),
    }
