"""
Verify actual fighter stats - check if model is using wrong data
"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import src.data.config

logger.info("="*80)
logger.info("VERIFYING ACTUAL FIGHTER STATS")
logger.info("="*80)

# Load data
raw_data = pd.read_csv(config.DATA_PATH)
raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])

fighters_to_check = [
    ('Jack Della Maddalena', 'Islam Makhachev'),
    ('Bo Nickal', 'Rodolfo Vieira')
]

for f1_name, f2_name in fighters_to_check:
    logger.info("\n" + "="*80)
    logger.info("FIGHT: {f1_name} vs {f2_name}")
    logger.info("="*80)
    
    # Find all fights for each fighter
    f1_fights = raw_data[
        (raw_data['f_1_name'] == f1_name) | 
        (raw_data['f_2_name'] == f1_name)
    ].sort_values('event_date')
    
    f2_fights = raw_data[
        (raw_data['f_1_name'] == f2_name) | 
        (raw_data['f_2_name'] == f2_name)
    ].sort_values('event_date')
    
    logger.info("\n{f1_name} - Found {len(f1_fights)} fights")
    if len(f1_fights) > 0:
        latest_f1 = f1_fights.iloc[-1]
        f1_was_f1 = latest_f1['f_1_name'] == f1_name
        
        logger.info("  Latest fight: {latest_f1['event_date']} vs {latest_f1['f_2_name'] if f1_was_f1 else latest_f1['f_1_name']}")
        
        if f1_was_f1:
            logger.info("  Win %: {latest_f1['f_1_win_pct']:.1%}")
            logger.info("  Strikes/min: {latest_f1['f_1_slpm']:.2f}")
            logger.info("  Strike accuracy: {latest_f1['f_1_str_acc']:.1%}")
            logger.info("  Takedowns/15min: {latest_f1['f_1_td_avg']:.2f}")
            logger.info("  Total fights: {latest_f1['f_1_total_fights']:.0f}")
        else:
            logger.info("  Win %: {latest_f1['f_2_win_pct']:.1%}")
            logger.info("  Strikes/min: {latest_f1['f_2_slpm']:.2f}")
            logger.info("  Strike accuracy: {latest_f1['f_2_str_acc']:.1%}")
            logger.info("  Takedowns/15min: {latest_f1['f_2_td_avg']:.2f}")
            logger.info("  Total fights: {latest_f1['f_2_total_fights']:.0f}")
    
    logger.info("\n{f2_name} - Found {len(f2_fights)} fights")
    if len(f2_fights) > 0:
        latest_f2 = f2_fights.iloc[-1]
        f2_was_f1 = latest_f2['f_1_name'] == f2_name
        
        logger.info("  Latest fight: {latest_f2['event_date']} vs {latest_f2['f_2_name'] if f2_was_f1 else latest_f2['f_1_name']}")
        
        if f2_was_f1:
            logger.info("  Win %: {latest_f2['f_1_win_pct']:.1%}")
            logger.info("  Strikes/min: {latest_f2['f_1_slpm']:.2f}")
            logger.info("  Strike accuracy: {latest_f2['f_1_str_acc']:.1%}")
            logger.info("  Takedowns/15min: {latest_f2['f_1_td_avg']:.2f}")
            logger.info("  Total fights: {latest_f2['f_1_total_fights']:.0f}")
        else:
            logger.info("  Win %: {latest_f2['f_2_win_pct']:.1%}")
            logger.info("  Strikes/min: {latest_f2['f_2_slpm']:.2f}")
            logger.info("  Strike accuracy: {latest_f2['f_2_str_acc']:.1%}")
            logger.info("  Takedowns/15min: {latest_f2['f_2_td_avg']:.2f}")
            logger.info("  Total fights: {latest_f2['f_2_total_fights']:.0f}")
    
    # Calculate differences
    if len(f1_fights) > 0 and len(f2_fights) > 0:
        latest_f1 = f1_fights.iloc[-1]
        latest_f2 = f2_fights.iloc[-1]
        f1_was_f1 = latest_f1['f_1_name'] == f1_name
        f2_was_f1 = latest_f2['f_1_name'] == f2_name
        
        if f1_was_f1:
            f1_win_pct = latest_f1['f_1_win_pct']
            f1_td = latest_f1['f_1_td_avg']
            f1_fights_count = latest_f1['f_1_total_fights']
        else:
            f1_win_pct = latest_f1['f_2_win_pct']
            f1_td = latest_f1['f_2_td_avg']
            f1_fights_count = latest_f1['f_2_total_fights']
        
        if f2_was_f1:
            f2_win_pct = latest_f2['f_1_win_pct']
            f2_td = latest_f2['f_1_td_avg']
            f2_fights_count = latest_f2['f_1_total_fights']
        else:
            f2_win_pct = latest_f2['f_2_win_pct']
            f2_td = latest_f2['f_2_td_avg']
            f2_fights_count = latest_f2['f_2_total_fights']
        
        logger.info("\nACTUAL DIFFERENCES:")
        logger.info("  Win % diff: {f1_name} {f1_win_pct - f2_win_pct:+.1%} vs {f2_name}")
        logger.info("  Takedowns diff: {f1_name} {f1_td - f2_td:+.2f} vs {f2_name}")
        logger.info("  Total fights diff: {f1_name} {f1_fights_count - f2_fights_count:+.0f} vs {f2_name}")

logger.info("\n" + "="*80)
logger.info("CHECKING WHAT THE MODEL ACTUALLY USED")
logger.info("="*80)



