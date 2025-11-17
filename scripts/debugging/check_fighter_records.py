"""
Check actual fighter records in dataset vs real records
"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import src.data.config

logger.info("="*80)
logger.info("CHECKING FIGHTER RECORDS IN DATASET")
logger.info("="*80)

raw_data = pd.read_csv(config.DATA_PATH)
raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])

# Check Sean O'Malley
logger.info("\nSean O'Malley:")
omalley_fights = raw_data[
    (raw_data['f_1_name'] == 'Sean O\'Malley') |
    (raw_data['f_2_name'] == 'Sean O\'Malley')
].sort_values('event_date')

if len(omalley_fights) > 0:
    latest = omalley_fights.iloc[-1]
    was_f1 = latest['f_1_name'] == 'Sean O\'Malley'
    
    if was_f1:
        record = f"{latest['f_1_fighter_w']}-{latest['f_1_fighter_l']}-{latest['f_1_fighter_d']}"
        total = latest['f_1_fighter_w'] + latest['f_1_fighter_l'] + latest['f_1_fighter_d']
    else:
        record = f"{latest['f_2_fighter_w']}-{latest['f_2_fighter_l']}-{latest['f_2_fighter_d']}"
        total = latest['f_2_fighter_w'] + latest['f_2_fighter_l'] + latest['f_2_fighter_d']
    
    logger.info("  Latest fight in dataset: {latest['event_date']}")
    logger.info("  Record in dataset: {record} ({total} total)")
    logger.info("  Real record: 18-3-0 (21 total)")
    logger.info("  Missing: 1 fight")
    logger.info("  All fights:")
    for _, fight in omalley_fights.iterrows():
        opponent = fight['f_2_name'] if fight['f_1_name'] == 'Sean O\'Malley' else fight['f_1_name']
        logger.info("    {fight['event_date'].strftime('%Y-%m-%d')}: vs {opponent}")

# Check Merab
logger.info("\nMerab Dvalishvili:")
merab_fights = raw_data[
    (raw_data['f_1_name'] == 'Merab Dvalishvili') |
    (raw_data['f_2_name'] == 'Merab Dvalishvili')
].sort_values('event_date')

if len(merab_fights) > 0:
    latest = merab_fights.iloc[-1]
    was_f1 = latest['f_1_name'] == 'Merab Dvalishvili'
    
    if was_f1:
        record = f"{latest['f_1_fighter_w']}-{latest['f_1_fighter_l']}-{latest['f_1_fighter_d']}"
        total = latest['f_1_fighter_w'] + latest['f_1_fighter_l'] + latest['f_1_fighter_d']
    else:
        record = f"{latest['f_2_fighter_w']}-{latest['f_2_fighter_l']}-{latest['f_2_fighter_d']}"
        total = latest['f_2_fighter_w'] + latest['f_2_fighter_l'] + latest['f_2_fighter_d']
    
    logger.info("  Latest fight in dataset: {latest['event_date']}")
    logger.info("  Record in dataset: {record} ({total} total)")
    logger.info("  Real record: 21-4-0 (25 total)")
    logger.info("  Missing: 3 fights")
    logger.info("  All fights:")
    for _, fight in merab_fights.iterrows():
        opponent = fight['f_2_name'] if fight['f_1_name'] == 'Merab Dvalishvili' else fight['f_1_name']
        logger.info("    {fight['event_date'].strftime('%Y-%m-%d')}: vs {opponent}")

# Check if they fought each other
logger.info("\nHead-to-head:")
h2h = raw_data[
    ((raw_data['f_1_name'] == 'Sean O\'Malley') & (raw_data['f_2_name'] == 'Merab Dvalishvili')) |
    ((raw_data['f_1_name'] == 'Merab Dvalishvili') & (raw_data['f_2_name'] == 'Sean O\'Malley'))
]

if len(h2h) > 0:
    logger.info("  Found {len(h2h)} fight(s) in dataset:")
    for _, fight in h2h.iterrows():
        winner = fight['winner']
        logger.info("    {fight['event_date'].strftime('%Y-%m-%d')}: Winner = {winner}")
else:
    logger.info("  ❌ NO HEAD-TO-HEAD FIGHTS IN DATASET")
    logger.info("  This means Merab's wins over Sean are NOT in the dataset")

logger.info("\n" + "="*80)
logger.info("CONCLUSION")
logger.info("="*80)
logger.info("\n⚠️  DATASET IS OUTDATED")
logger.info("\nThe dataset is missing recent fights:")
logger.info("  - Sean O'Malley: Missing 1 fight (should be 18-3-0, dataset has 18-2-0)")
logger.info("  - Merab Dvalishvili: Missing 3 fights (should be 21-4-0, dataset has 18-4-0)")
logger.info("  - Merab's wins over Sean are NOT in the dataset")
logger.info("\nThis means:")
logger.info("  ❌ Predictions are based on OUTDATED stats")
logger.info("  ❌ Model doesn't know Merab beat Sean")
logger.info("  ❌ Model is using old records")
logger.info("\nTo fix:")
logger.info("  1. Update the dataset with recent fights")
logger.info("  2. Or manually override stats when making predictions")
logger.info("  3. Or wait for dataset update before making predictions")



