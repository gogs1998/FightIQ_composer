"""
Update existing fighter records with finish statistics
"""
import sys
from utils.logger import get_logger
logger = get_logger(__name__)
import os

# Add parent directories to path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

import pandas as pd
import config
from fighter_database.fighter_db import FighterDatabase, FighterRecord

def calculate_finish_stats(fighter_name: str, fighter_fights: pd.DataFrame) -> dict:
    """Calculate finish statistics for a fighter from their fight history"""
    ko_tko_wins = 0
    submission_wins = 0
    decision_wins = 0
    ko_tko_losses = 0
    submission_losses = 0
    decision_losses = 0
    
    for _, fight in fighter_fights.iterrows():
        if pd.isna(fight.get('winner')) or pd.isna(fight.get('result')):
            continue
        
        winner = fight['winner']
        result = str(fight['result']).lower()
        
        # Determine if fighter won
        fighter_won = winner == fighter_name
        
        # Categorize result
        if 'ko' in result or 'tko' in result:
            if fighter_won:
                ko_tko_wins += 1
            else:
                ko_tko_losses += 1
        elif 'submission' in result or 'sub' in result:
            if fighter_won:
                submission_wins += 1
            else:
                submission_losses += 1
        elif 'decision' in result:
            if fighter_won:
                decision_wins += 1
            else:
                decision_losses += 1
    
    # Calculate rates
    total_wins = ko_tko_wins + submission_wins + decision_wins
    
    finish_rate = (ko_tko_wins + submission_wins) / total_wins if total_wins > 0 else 0.0
    ko_tko_rate = ko_tko_wins / total_wins if total_wins > 0 else 0.0
    submission_rate = submission_wins / total_wins if total_wins > 0 else 0.0
    decision_rate = decision_wins / total_wins if total_wins > 0 else 0.0
    
    return {
        'ko_tko_wins': ko_tko_wins,
        'submission_wins': submission_wins,
        'decision_wins': decision_wins,
        'ko_tko_losses': ko_tko_losses,
        'submission_losses': submission_losses,
        'decision_losses': decision_losses,
        'finish_rate': finish_rate,
        'ko_tko_rate': ko_tko_rate,
        'submission_rate': submission_rate,
        'decision_rate': decision_rate,
    }

def update_finish_stats():
    """Update all fighters with finish statistics"""
    logger.info("="*80)
    logger.info("UPDATING FINISH STATISTICS")
    logger.info("="*80)
    
    # Load raw data
    logger.info("\nLoading raw data...")
    # Resolve path relative to this script's location (go up two levels from fighter_database to root)
    root_dir = os.path.dirname(parent_dir)
    data_path = os.path.join(root_dir, 'UFC_full_data_silver.csv')
    raw_data = pd.read_csv(data_path)
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    logger.info("  Loaded {len(raw_data)} fights")
    
    # Initialize database
    db = FighterDatabase('fighters.db')
    all_fighters = db.get_all_fighters()
    logger.info("\nFound {len(all_fighters)} fighters in database")
    
    # Process each fighter
    logger.info("\nUpdating finish statistics...")
    updated = 0
    
    for fighter in all_fighters:
        try:
            # Find all fights for this fighter
            fighter_fights = raw_data[
                (raw_data['f_1_name'] == fighter.name) |
                (raw_data['f_2_name'] == fighter.name)
            ].sort_values('event_date')
            
            if len(fighter_fights) == 0:
                continue
            
            # Calculate finish stats
            finish_stats = calculate_finish_stats(fighter.name, fighter_fights)
            
            # Update fighter record
            updated_fighter = FighterRecord(
                name=fighter.name,
                wins=fighter.wins,
                losses=fighter.losses,
                draws=fighter.draws,
                no_contests=fighter.no_contests,
                total_fights=fighter.total_fights,
                win_pct=fighter.win_pct,
                td_avg=fighter.td_avg,
                slpm=fighter.slpm,
                str_acc=fighter.str_acc,
                sapm=fighter.sapm,
                str_def=fighter.str_def,
                td_acc=fighter.td_acc,
                td_def=fighter.td_def,
                sub_avg=fighter.sub_avg,
                height_cm=fighter.height_cm,
                reach_cm=fighter.reach_cm,
                weight_lbs=fighter.weight_lbs,
                stance=fighter.stance,
                dob=fighter.dob,
                last_fight_date=fighter.last_fight_date,
                **finish_stats
            )
            
            db.add_fighter(updated_fighter, validate=True)
            updated += 1
            
            if updated % 100 == 0:
                logger.info("  Updated {updated}/{len(all_fighters)} fighters...")
                
        except Exception as e:
            logger.info("  ❌ Error updating {fighter.name}: {e}")
    
    logger.info("\n✅ Updated {updated} fighters with finish statistics")
    logger.info("="*80)

if __name__ == '__main__':
    update_finish_stats()

