"""
Verify that fighter stats are correctly extracted and copied
This should be run before making predictions to ensure data integrity
"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import src.data.config
from predict_ufc_322 import TransparentPredictor

def verify_fighter_stats(fight_dict, expected_stats=None):
    """
    Verify that a fighter's stats are correctly extracted
    
    Args:
        fight_dict: Dict with f_1_name, f_2_name, etc.
        expected_stats: Optional dict with expected values to verify
    
    Returns:
        dict with verification results
    """
    raw_data = pd.read_csv(config.DATA_PATH)
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    
    f1_name = fight_dict['f_1_name']
    f2_name = fight_dict['f_2_name']
    
    # Find fighters in dataset
    f1_matches = raw_data[
        (raw_data['f_1_name'] == f1_name) | 
        (raw_data['f_2_name'] == f1_name)
    ]
    f2_matches = raw_data[
        (raw_data['f_1_name'] == f2_name) | 
        (raw_data['f_2_name'] == f2_name)
    ]
    
    if len(f1_matches) == 0:
        return {'valid': False, 'error': f'{f1_name} not found in dataset'}
    if len(f2_matches) == 0:
        return {'valid': False, 'error': f'{f2_name} not found in dataset'}
    
    # Get latest fight for each
    f1_latest = f1_matches.sort_values('event_date').iloc[-1]
    f2_latest = f2_matches.sort_values('event_date').iloc[-1]
    
    f1_was_f1 = f1_latest['f_1_name'] == f1_name
    f2_was_f1 = f2_latest['f_1_name'] == f2_name
    
    # Extract actual stats
    if f1_was_f1:
        f1_td = f1_latest['f_1_fighter_TD_Avg']
        f1_fights = f1_latest['f_1_fighter_w'] + f1_latest['f_1_fighter_l'] + f1_latest['f_1_fighter_d']
        f1_win_pct = f1_latest['f_1_fighter_w'] / (f1_fights + 1)
    else:
        f1_td = f1_latest['f_2_fighter_TD_Avg']
        f1_fights = f1_latest['f_2_fighter_w'] + f1_latest['f_2_fighter_l'] + f1_latest['f_2_fighter_d']
        f1_win_pct = f1_latest['f_2_fighter_w'] / (f1_fights + 1)
    
    if f2_was_f1:
        f2_td = f2_latest['f_1_fighter_TD_Avg']
        f2_fights = f2_latest['f_1_fighter_w'] + f2_latest['f_1_fighter_l'] + f2_latest['f_1_fighter_d']
        f2_win_pct = f2_latest['f_1_fighter_w'] / (f2_fights + 1)
    else:
        f2_td = f2_latest['f_2_fighter_TD_Avg']
        f2_fights = f2_latest['f_2_fighter_w'] + f2_latest['f_2_fighter_l'] + f2_latest['f_2_fighter_d']
        f2_win_pct = f2_latest['f_2_fighter_w'] / (f2_fights + 1)
    
    actual_stats = {
        'f1_name': f1_name,
        'f1_td_avg': f1_td,
        'f1_total_fights': f1_fights,
        'f1_win_pct': f1_win_pct,
        'f2_name': f2_name,
        'f2_td_avg': f2_td,
        'f2_total_fights': f2_fights,
        'f2_win_pct': f2_win_pct,
    }
    
    # Now test what add_manual_fights produces
    predictor = TransparentPredictor()
    manual_fights = predictor.add_manual_fights([fight_dict])
    
    if len(manual_fights) == 0:
        return {'valid': False, 'error': 'add_manual_fights returned empty'}
    
    manual_fight = manual_fights.iloc[0]
    
    # Extract stats from manual fight
    manual_f1_td = manual_fight['f_1_fighter_TD_Avg']
    manual_f1_fights = manual_fight['f_1_fighter_w'] + manual_fight['f_1_fighter_l'] + manual_fight['f_1_fighter_d']
    manual_f1_win_pct = manual_fight['f_1_fighter_w'] / (manual_f1_fights + 1)
    
    manual_f2_td = manual_fight['f_2_fighter_TD_Avg']
    manual_f2_fights = manual_fight['f_2_fighter_w'] + manual_fight['f_2_fighter_l'] + manual_fight['f_2_fighter_d']
    manual_f2_win_pct = manual_fight['f_2_fighter_w'] / (manual_f2_fights + 1)
    
    manual_stats = {
        'f1_td_avg': manual_f1_td,
        'f1_total_fights': manual_f1_fights,
        'f1_win_pct': manual_f1_win_pct,
        'f2_td_avg': manual_f2_td,
        'f2_total_fights': manual_f2_fights,
        'f2_win_pct': manual_f2_win_pct,
    }
    
    # Compare
    errors = []
    if abs(actual_stats['f1_td_avg'] - manual_stats['f1_td_avg']) > 0.01:
        errors.append(f"F1 TD_Avg mismatch: expected {actual_stats['f1_td_avg']}, got {manual_stats['f1_td_avg']}")
    if actual_stats['f1_total_fights'] != manual_stats['f1_total_fights']:
        errors.append(f"F1 total fights mismatch: expected {actual_stats['f1_total_fights']}, got {manual_stats['f1_total_fights']}")
    if abs(actual_stats['f1_win_pct'] - manual_stats['f1_win_pct']) > 0.001:
        errors.append(f"F1 win pct mismatch: expected {actual_stats['f1_win_pct']:.3f}, got {manual_stats['f1_win_pct']:.3f}")
    
    if abs(actual_stats['f2_td_avg'] - manual_stats['f2_td_avg']) > 0.01:
        errors.append(f"F2 TD_Avg mismatch: expected {actual_stats['f2_td_avg']}, got {manual_stats['f2_td_avg']}")
    if actual_stats['f2_total_fights'] != manual_stats['f2_total_fights']:
        errors.append(f"F2 total fights mismatch: expected {actual_stats['f2_total_fights']}, got {manual_stats['f2_total_fights']}")
    if abs(actual_stats['f2_win_pct'] - manual_stats['f2_win_pct']) > 0.001:
        errors.append(f"F2 win pct mismatch: expected {actual_stats['f2_win_pct']:.3f}, got {manual_stats['f2_win_pct']:.3f}")
    
    # Verify names match
    if manual_fight['f_1_name'] != f1_name:
        errors.append(f"F1 name mismatch: expected {f1_name}, got {manual_fight['f_1_name']}")
    if manual_fight['f_2_name'] != f2_name:
        errors.append(f"F2 name mismatch: expected {f2_name}, got {manual_fight['f_2_name']}")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'actual_stats': actual_stats,
        'manual_stats': manual_stats,
    }

def verify_all_ufc_322_fights():
    """Verify all UFC 322 fights"""
    from predict_ufc_322_manual import UFC_322_FIGHTS
    
    logger.info("="*80)
    logger.info("VERIFYING ALL UFC 322 FIGHTS")
    logger.info("="*80)
    
    all_valid = True
    for i, fight in enumerate(UFC_322_FIGHTS, 1):
        logger.info("\n[{i}/{len(UFC_322_FIGHTS)}] {fight['f_1_name']} vs {fight['f_2_name']}")
        result = verify_fighter_stats(fight)
        
        if result['valid']:
            logger.info("  ✅ VALID - Stats match")
            logger.info("    {fight['f_1_name']}: {result['actual_stats']['f1_td_avg']:.2f} TD, {result['actual_stats']['f1_total_fights']} fights")
            logger.info("    {fight['f_2_name']}: {result['actual_stats']['f2_td_avg']:.2f} TD, {result['actual_stats']['f2_total_fights']} fights")
        else:
            errors = result.get('errors', [result.get('error', 'Unknown error')])
            logger.info("  ❌ INVALID - {len(errors)} errors:")
            for error in errors:
                logger.info("    - {error}")
            all_valid = False
    
    logger.info("\n" + "="*80)
    if all_valid:
        logger.info("✅ ALL FIGHTS VERIFIED - Stats are correct")
    else:
        logger.info("❌ VERIFICATION FAILED - Some fights have incorrect stats")
    logger.info("="*80)
    
    return all_valid

if __name__ == '__main__':
    verify_all_ufc_322_fights()

