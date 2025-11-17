"""
Debug the stat copying bug in add_manual_fights
"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import src.data.config
from predict_ufc_322 import TransparentPredictor

logger.info("="*80)
logger.info("DEBUGGING STAT COPYING BUG")
logger.info("="*80)

# Load raw data
raw_data = pd.read_csv(config.DATA_PATH)
raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])

# Test fight
test_fight = {
    'f_1_name': 'Jack Della Maddalena',
    'f_2_name': 'Islam Makhachev',
    'event_date': '2025-11-15',
    'event_name': 'UFC 322',
    'f_1_odds': 3.40,
    'f_2_odds': 1.33
}

# Find fighters
f1_matches = raw_data[
    (raw_data['f_1_name'] == test_fight['f_1_name']) | 
    (raw_data['f_2_name'] == test_fight['f_1_name'])
]
f2_matches = raw_data[
    (raw_data['f_1_name'] == test_fight['f_2_name']) | 
    (raw_data['f_2_name'] == test_fight['f_2_name'])
]

f1_latest = f1_matches.sort_values('event_date').iloc[-1]
f2_latest = f2_matches.sort_values('event_date').iloc[-1]

f1_was_f1 = f1_latest['f_1_name'] == test_fight['f_1_name']
f2_was_f1 = f2_latest['f_1_name'] == test_fight['f_2_name']

logger.info("\nJDM latest fight:")
logger.info("  Was f1: {f1_was_f1}")
logger.info("  Opponent: {f1_latest['f_2_name'] if f1_was_f1 else f1_latest['f_1_name']}")
if f1_was_f1:
    logger.info("  TD_Avg: {f1_latest['f_1_fighter_TD_Avg']}")
    logger.info("  Total fights: {f1_latest['f_1_fighter_w'] + f1_latest['f_1_fighter_l'] + f1_latest['f_1_fighter_d']}")
else:
    logger.info("  TD_Avg: {f1_latest['f_2_fighter_TD_Avg']}")
    logger.info("  Total fights: {f1_latest['f_2_fighter_w'] + f1_latest['f_2_fighter_l'] + f1_latest['f_2_fighter_d']}")

logger.info("\nMakhachev latest fight:")
logger.info("  Was f1: {f2_was_f1}")
logger.info("  Opponent: {f2_latest['f_2_name'] if f2_was_f1 else f2_latest['f_1_name']}")
if f2_was_f1:
    logger.info("  TD_Avg: {f2_latest['f_1_fighter_TD_Avg']}")
    logger.info("  Total fights: {f2_latest['f_1_fighter_w'] + f2_latest['f_1_fighter_l'] + f2_latest['f_1_fighter_d']}")
else:
    logger.info("  TD_Avg: {f2_latest['f_2_fighter_TD_Avg']}")
    logger.info("  Total fights: {f2_latest['f_2_fighter_w'] + f2_latest['f_2_fighter_l'] + f2_latest['f_2_fighter_d']}")

# Simulate the buggy code
logger.info("\n" + "="*80)
logger.info("SIMULATING BUGGY CODE")
logger.info("="*80)

new_fight = f1_latest.copy()
new_fight['f_1_name'] = test_fight['f_1_name']
new_fight['f_2_name'] = test_fight['f_2_name']

logger.info("\nAfter copying f1_latest as base:")
logger.info("  f_1_fighter_TD_Avg: {new_fight['f_1_fighter_TD_Avg']}")
logger.info("  f_2_fighter_TD_Avg: {new_fight['f_2_fighter_TD_Avg']}")

# Try to copy f2 stats
logger.info("\nTrying to copy f2 stats (f2_was_f1={f2_was_f1}):")
for col in raw_data.columns:
    if col.startswith('f_2_'):
        base_col = col.replace('f_2_', 'f_1_')
        if f2_was_f1:
            # f2 was fighter 1 in their latest fight
            if base_col in f2_latest.index:  # BUG: f2_latest.index is column names, but we're checking wrong
                logger.info("  Copying {base_col} -> {col}")
                new_fight[col] = f2_latest[base_col]
        else:
            # f2 was fighter 2 in their latest fight
            if col in f2_latest.index:  # BUG: same issue
                logger.info("  Copying {col} -> {col}")
                new_fight[col] = f2_latest[col]

logger.info("\nAfter copying f2 stats:")
logger.info("  f_1_fighter_TD_Avg: {new_fight['f_1_fighter_TD_Avg']}")
logger.info("  f_2_fighter_TD_Avg: {new_fight['f_2_fighter_TD_Avg']}")

# Check what should happen
logger.info("\n" + "="*80)
logger.info("WHAT SHOULD HAPPEN")
logger.info("="*80)

if f2_was_f1:
    # f2 was f1, so copy f_1_* -> f_2_*
    logger.info("f2 was f1, so copy f_1_* columns to f_2_* columns")
    for col in raw_data.columns:
        if col.startswith('f_2_fighter_'):
            base_col = col.replace('f_2_', 'f_1_')
            if base_col in f2_latest:
                logger.info("  {base_col} ({f2_latest[base_col]}) -> {col}")
else:
    # f2 was f2, so copy f_2_* -> f_2_*
    logger.info("f2 was f2, so copy f_2_* columns to f_2_* columns")
    for col in raw_data.columns:
        if col.startswith('f_2_fighter_'):
            if col in f2_latest:
                logger.info("  {col} ({f2_latest[col]}) -> {col}")



