"""
Check actual fighter stats from the data
"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import src.data.config

logger.info("="*80)
logger.info("CHECKING ACTUAL FIGHTER STATS")
logger.info("="*80)

raw_data = pd.read_csv(config.DATA_PATH)
raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])

def get_fighter_stats(name, data):
    """Get latest stats for a fighter"""
    fights = data[
        (data['f_1_name'] == name) | 
        (data['f_2_name'] == name)
    ].sort_values('event_date')
    
    if len(fights) == 0:
        return None
    
    latest = fights.iloc[-1]
    was_f1 = latest['f_1_name'] == name
    
    if was_f1:
        stats = {
            'name': name,
            'latest_fight': latest['event_date'],
            'opponent': latest['f_2_name'],
            'wins': latest['f_1_fighter_w'],
            'losses': latest['f_1_fighter_l'],
            'draws': latest['f_1_fighter_d'],
            'total_fights': latest['f_1_fighter_w'] + latest['f_1_fighter_l'] + latest['f_1_fighter_d'],
            'win_pct': latest['f_1_fighter_w'] / (latest['f_1_fighter_w'] + latest['f_1_fighter_l'] + latest['f_1_fighter_d'] + 1),
            'td_avg': latest['f_1_fighter_TD_Avg'],
            'slpm': latest['f_1_fighter_SlpM'],
            'str_acc': latest['f_1_fighter_Str_Acc'],
        }
    else:
        stats = {
            'name': name,
            'latest_fight': latest['event_date'],
            'opponent': latest['f_1_name'],
            'wins': latest['f_2_fighter_w'],
            'losses': latest['f_2_fighter_l'],
            'draws': latest['f_2_fighter_d'],
            'total_fights': latest['f_2_fighter_w'] + latest['f_2_fighter_l'] + latest['f_2_fighter_d'],
            'win_pct': latest['f_2_fighter_w'] / (latest['f_2_fighter_w'] + latest['f_2_fighter_l'] + latest['f_2_fighter_d'] + 1),
            'td_avg': latest['f_2_fighter_TD_Avg'],
            'slpm': latest['f_2_fighter_SlpM'],
            'str_acc': latest['f_2_fighter_Str_Acc'],
        }
    
    return stats

fighters = [
    'Jack Della Maddalena',
    'Islam Makhachev',
    'Bo Nickal',
    'Rodolfo Vieira'
]

for name in fighters:
    stats = get_fighter_stats(name, raw_data)
    if stats:
        logger.info("\n{name}:")
        logger.info("  Latest fight: {stats['latest_fight']} vs {stats['opponent']}")
        logger.info("  Record: {stats['wins']}-{stats['losses']}-{stats['draws']} ({stats['total_fights']} total fights)")
        logger.info("  Win %: {stats['win_pct']:.1%}")
        logger.info("  Takedowns/15min: {stats['td_avg']:.2f}")
        logger.info("  Strikes/min: {stats['slpm']:.2f}")
        logger.info("  Strike accuracy: {stats['str_acc']:.1%}")

# Compare fights
logger.info("\n" + "="*80)
logger.info("COMPARISONS")
logger.info("="*80)

jdm_stats = get_fighter_stats('Jack Della Maddalena', raw_data)
makhachev_stats = get_fighter_stats('Islam Makhachev', raw_data)

if jdm_stats and makhachev_stats:
    logger.info("\nJDM vs Makhachev:")
    logger.info("  Win % diff: JDM {jdm_stats['win_pct'] - makhachev_stats['win_pct']:+.1%}")
    logger.info("  Takedowns diff: JDM {jdm_stats['td_avg'] - makhachev_stats['td_avg']:+.2f}")
    logger.info("  Total fights diff: JDM {jdm_stats['total_fights'] - makhachev_stats['total_fights']:+.0f}")

nickal_stats = get_fighter_stats('Bo Nickal', raw_data)
vieira_stats = get_fighter_stats('Rodolfo Vieira', raw_data)

if nickal_stats and vieira_stats:
    logger.info("\nNickal vs Vieira:")
    logger.info("  Win % diff: Nickal {nickal_stats['win_pct'] - vieira_stats['win_pct']:+.1%}")
    logger.info("  Takedowns diff: Nickal {nickal_stats['td_avg'] - vieira_stats['td_avg']:+.2f}")
    logger.info("  Total fights diff: Nickal {nickal_stats['total_fights'] - vieira_stats['total_fights']:+.0f}")



