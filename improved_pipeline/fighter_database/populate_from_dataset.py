"""
Populate fighter database from existing dataset
Initial population with validation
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
        was_f1 = fight['f_1_name'] == fighter_name
        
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
    total_losses = ko_tko_losses + submission_losses + decision_losses
    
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

def populate_database():
    """Populate fighter database from raw dataset"""
    logger.info("="*80)
    logger.info("POPULATING FIGHTER DATABASE FROM DATASET")
    logger.info("="*80)
    
    # Load raw data
    logger.info("\nLoading raw data...")
    raw_data = pd.read_csv(config.DATA_PATH)
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    logger.info("  Loaded {len(raw_data)} fights")
    
    # Initialize database
    db = FighterDatabase('fighters.db')
    
    # Get all unique fighters
    logger.info("\nExtracting unique fighters...")
    all_fighters = set()
    for _, row in raw_data.iterrows():
        all_fighters.add(row['f_1_name'])
        all_fighters.add(row['f_2_name'])
    
    logger.info("  Found {len(all_fighters)} unique fighters")
    
    # Process each fighter
    logger.info("\nProcessing fighters...")
    processed = 0
    errors = []
    
    for fighter_name in sorted(all_fighters):
        try:
            # Find all fights for this fighter
            fighter_fights = raw_data[
                (raw_data['f_1_name'] == fighter_name) |
                (raw_data['f_2_name'] == fighter_name)
            ].sort_values('event_date')
            
            if len(fighter_fights) == 0:
                continue
            
            # Calculate finish statistics from all fights
            finish_stats = calculate_finish_stats(fighter_name, fighter_fights)
            
            # Get latest fight for stats
            latest_fight = fighter_fights.iloc[-1]
            was_f1 = latest_fight['f_1_name'] == fighter_name
            
            # Extract stats
            if was_f1:
                wins = int(latest_fight['f_1_fighter_w']) if pd.notna(latest_fight['f_1_fighter_w']) else 0
                losses = int(latest_fight['f_1_fighter_l']) if pd.notna(latest_fight['f_1_fighter_l']) else 0
                draws = int(latest_fight['f_1_fighter_d']) if pd.notna(latest_fight['f_1_fighter_d']) else 0
                no_contests = int(latest_fight.get('f_1_fighter_nc_dq', 0) or 0) if pd.notna(latest_fight.get('f_1_fighter_nc_dq')) else 0
                total_fights = wins + losses + draws + no_contests
                win_pct = wins / (total_fights + 1) if total_fights > 0 else 0.0
                
                fighter_record = FighterRecord(
                    name=fighter_name,
                    wins=wins,
                    losses=losses,
                    draws=draws,
                    no_contests=no_contests,
                    total_fights=total_fights,
                    win_pct=win_pct,
                    td_avg=float(latest_fight['f_1_fighter_TD_Avg']) if pd.notna(latest_fight['f_1_fighter_TD_Avg']) else 0.0,
                    slpm=float(latest_fight['f_1_fighter_SlpM']) if pd.notna(latest_fight['f_1_fighter_SlpM']) else 0.0,
                    str_acc=float(latest_fight['f_1_fighter_Str_Acc']) if pd.notna(latest_fight['f_1_fighter_Str_Acc']) else 0.0,
                    sapm=float(latest_fight['f_1_fighter_SApM']) if pd.notna(latest_fight['f_1_fighter_SApM']) else 0.0,
                    str_def=float(latest_fight['f_1_fighter_Str_Def']) if pd.notna(latest_fight['f_1_fighter_Str_Def']) else 0.0,
                    td_acc=float(latest_fight['f_1_fighter_TD_Acc']) if pd.notna(latest_fight['f_1_fighter_TD_Acc']) else 0.0,
                    td_def=float(latest_fight['f_1_fighter_TD_Def']) if pd.notna(latest_fight['f_1_fighter_TD_Def']) else 0.0,
                    sub_avg=float(latest_fight['f_1_fighter_Sub_Avg']) if pd.notna(latest_fight['f_1_fighter_Sub_Avg']) else 0.0,
                    height_cm=float(latest_fight['f_1_fighter_height_cm']) if pd.notna(latest_fight.get('f_1_fighter_height_cm')) else None,
                    reach_cm=float(latest_fight['f_1_fighter_reach_cm']) if pd.notna(latest_fight.get('f_1_fighter_reach_cm')) else None,
                    weight_lbs=float(latest_fight['f_1_fighter_weight_lbs']) if pd.notna(latest_fight.get('f_1_fighter_weight_lbs')) else None,
                    stance=latest_fight.get('f_1_fighter_stance'),
                    dob=str(latest_fight.get('f_1_fighter_dob')) if pd.notna(latest_fight.get('f_1_fighter_dob')) else None,
                    last_fight_date=latest_fight['event_date'].strftime('%Y-%m-%d'),
                    **finish_stats
                )
            else:
                wins = int(latest_fight['f_2_fighter_w']) if pd.notna(latest_fight['f_2_fighter_w']) else 0
                losses = int(latest_fight['f_2_fighter_l']) if pd.notna(latest_fight['f_2_fighter_l']) else 0
                draws = int(latest_fight['f_2_fighter_d']) if pd.notna(latest_fight['f_2_fighter_d']) else 0
                no_contests = int(latest_fight.get('f_2_fighter_nc_dq', 0) or 0) if pd.notna(latest_fight.get('f_2_fighter_nc_dq')) else 0
                total_fights = wins + losses + draws + no_contests
                win_pct = wins / (total_fights + 1) if total_fights > 0 else 0.0
                
                fighter_record = FighterRecord(
                    name=fighter_name,
                    wins=wins,
                    losses=losses,
                    draws=draws,
                    no_contests=no_contests,
                    total_fights=total_fights,
                    win_pct=win_pct,
                    td_avg=float(latest_fight['f_2_fighter_TD_Avg']) if pd.notna(latest_fight['f_2_fighter_TD_Avg']) else 0.0,
                    slpm=float(latest_fight['f_2_fighter_SlpM']) if pd.notna(latest_fight['f_2_fighter_SlpM']) else 0.0,
                    str_acc=float(latest_fight['f_2_fighter_Str_Acc']) if pd.notna(latest_fight['f_2_fighter_Str_Acc']) else 0.0,
                    sapm=float(latest_fight['f_2_fighter_SApM']) if pd.notna(latest_fight['f_2_fighter_SApM']) else 0.0,
                    str_def=float(latest_fight['f_2_fighter_Str_Def']) if pd.notna(latest_fight['f_2_fighter_Str_Def']) else 0.0,
                    td_acc=float(latest_fight['f_2_fighter_TD_Acc']) if pd.notna(latest_fight['f_2_fighter_TD_Acc']) else 0.0,
                    td_def=float(latest_fight['f_2_fighter_TD_Def']) if pd.notna(latest_fight['f_2_fighter_TD_Def']) else 0.0,
                    sub_avg=float(latest_fight['f_2_fighter_Sub_Avg']) if pd.notna(latest_fight['f_2_fighter_Sub_Avg']) else 0.0,
                    height_cm=float(latest_fight['f_2_fighter_height_cm']) if pd.notna(latest_fight.get('f_2_fighter_height_cm')) else None,
                    reach_cm=float(latest_fight['f_2_fighter_reach_cm']) if pd.notna(latest_fight.get('f_2_fighter_reach_cm')) else None,
                    weight_lbs=float(latest_fight['f_2_fighter_weight_lbs']) if pd.notna(latest_fight.get('f_2_fighter_weight_lbs')) else None,
                    stance=latest_fight.get('f_2_fighter_stance'),
                    dob=str(latest_fight.get('f_2_fighter_dob')) if pd.notna(latest_fight.get('f_2_fighter_dob')) else None,
                    last_fight_date=latest_fight['event_date'].strftime('%Y-%m-%d'),
                    **finish_stats
                )
            
            # Add to database
            db.add_fighter(fighter_record, validate=True)
            processed += 1
            
            if processed % 100 == 0:
                logger.info("  Processed {processed}/{len(all_fighters)} fighters...")
                
        except Exception as e:
            errors.append((fighter_name, str(e)))
            logger.info("  ❌ Error processing {fighter_name}: {e}")
    
    logger.info("\n✅ Processed {processed} fighters")
    if errors:
        logger.info("❌ {len(errors)} errors occurred")
        for fighter, error in errors[:10]:
            logger.info("  - {fighter}: {error}")
    
    # Verify integrity
    logger.info("\nVerifying database integrity...")
    integrity = db.verify_integrity()
    if integrity['status'] == 'pass':
        logger.info("  ✅ Integrity check passed")
    else:
        logger.info("  ❌ Integrity check failed: {integrity['issue_count']} issues")
        for issue in integrity['issues'][:10]:
            logger.info("    - {issue}")
    
    logger.info("\n" + "="*80)
    logger.info("DATABASE POPULATION COMPLETE")
    logger.info("="*80)
    logger.info("Fighters in database: {len(db.get_all_fighters())}")
    logger.info("Database file: fighters.db")

if __name__ == '__main__':
    populate_database()

