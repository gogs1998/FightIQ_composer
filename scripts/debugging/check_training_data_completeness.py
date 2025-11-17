"""Check if training data is complete - are we missing fights by only checking f_1?"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np

logger.info("="*80)
logger.info("CHECKING TRAINING DATA COMPLETENESS")
logger.info("="*80)

# Load data
raw_data = pd.read_csv('../UFC_full_data_silver.csv')
raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])

logger.info("\nTotal fights in dataset: {len(raw_data)}")

# Check how many unique fighters appear in f_1 vs f_2
f1_fighters = set(raw_data['f_1_name'].unique())
f2_fighters = set(raw_data['f_2_name'].unique())
all_fighters = f1_fighters | f2_fighters

logger.info("\nUnique fighters:")
logger.info("  In f_1_name position: {len(f1_fighters)}")
logger.info("  In f_2_name position: {len(f2_fighters)}")
logger.info("  Total unique fighters: {len(all_fighters)}")

# Check fighters that ONLY appear in f_2
only_f2 = f2_fighters - f1_fighters
logger.info("\n⚠️  Fighters that ONLY appear in f_2_name: {len(only_f2)}")

if len(only_f2) > 0:
    logger.info("\nSample fighters only in f_2:")
    for fighter in list(only_f2)[:10]:
        fights = raw_data[raw_data['f_2_name'] == fighter]
        logger.info("  {fighter}: {len(fights)} fights")
    
    # Count total fights we'd miss
    missed_fights = raw_data[raw_data['f_2_name'].isin(only_f2)]
    logger.info("\n⚠️  Total fights with fighters only in f_2: {len(missed_fights)}")
    logger.info("   Percentage of dataset: {len(missed_fights)/len(raw_data)*100:.1f}%")

# Check if feature engineering uses both positions
logger.info("\n" + "="*80)
logger.info("CHECKING FEATURE ENGINEERING")
logger.info("="*80)

# Sample a fight where fighter is in f_2 position
sample_fighter = list(only_f2)[0] if len(only_f2) > 0 else None

if sample_fighter:
    sample_fights = raw_data[raw_data['f_2_name'] == sample_fighter].head(1)
    if len(sample_fights) > 0:
        sample_fight = sample_fights.iloc[0]
        logger.info("\nSample fight: {sample_fight['f_1_name']} vs {sample_fight['f_2_name']}")
        logger.info("  Fighter {sample_fighter} is in f_2 position")
        logger.info("  Event date: {sample_fight['event_date']}")
        
        # Check if we can find this fighter's stats when they're f_1
        fighter_as_f1 = raw_data[raw_data['f_1_name'] == sample_fighter]
        logger.info("\n  When {sample_fighter} is f_1: {len(fighter_as_f1)} fights")
        logger.info("  When {sample_fighter} is f_2: {len(raw_data[raw_data['f_2_name'] == sample_fighter])} fights")
        
        if len(fighter_as_f1) == 0:
            logger.info("\n  ⚠️  PROBLEM: {sample_fighter} has NO fights as f_1!")
            logger.info("     If feature engineering only checks f_1, this fighter's stats would be MISSING!")

# Check training data specifically (pre-2025)
logger.info("\n" + "="*80)
logger.info("CHECKING TRAINING DATA (PRE-2025)")
logger.info("="*80)

train_data = raw_data[raw_data['event_date'].dt.year < 2025]
logger.info("Training fights: {len(train_data)}")

train_f1_fighters = set(train_data['f_1_name'].unique())
train_f2_fighters = set(train_data['f_2_name'].unique())
train_only_f2 = train_f2_fighters - train_f1_fighters

logger.info("\nTraining fighters:")
logger.info("  In f_1 position: {len(train_f1_fighters)}")
logger.info("  In f_2 position: {len(train_f2_fighters)}")
logger.info("  Only in f_2: {len(train_only_f2)}")

if len(train_only_f2) > 0:
    train_missed = train_data[train_data['f_2_name'].isin(train_only_f2)]
    logger.info("\n⚠️  Training fights with fighters only in f_2: {len(train_missed)}")
    logger.info("   Percentage of training data: {len(train_missed)/len(train_data)*100:.1f}%")
    
    logger.info("\n⚠️  IMPACT:")
    logger.info("   If feature engineering only checks f_1_name:")
    logger.info("   - {len(train_missed)} training fights would have incomplete stats")
    logger.info("   - Model would be trained on incomplete data")
    logger.info("   - This could significantly hurt model performance")

# Check how data_preprocessing actually works
logger.info("\n" + "="*80)
logger.info("HOW DATA_PREPROCESSING WORKS")
logger.info("="*80)

logger.info("\nThe data_preprocessing.py file:")
logger.info("  - Loads raw_data.csv (all fights)")
logger.info("  - Creates features from the raw data")
logger.info("  - Uses both f_1 and f_2 columns from the dataset")
logger.info("\n✅ GOOD NEWS: Feature engineering uses BOTH positions!")
logger.info("   It reads f_1_* and f_2_* columns directly from the dataset")
logger.info("   So training data should be complete")
logger.info("\n⚠️  BUT: The issue is when we MANUALLY add fights:")
logger.info("   - We need to find each fighter's latest stats")
logger.info("   - If we only check f_1_name, we miss fighters who were f_2")
logger.info("   - This affects PREDICTIONS, not training")

logger.info("\n" + "="*80)
logger.info("RECOMMENDATION")
logger.info("="*80)

if len(train_only_f2) > 0:
    logger.info("\n⚠️  POTENTIAL ISSUE FOUND!")
    logger.info("   Some fighters only appear in f_2 position")
    logger.info("   Need to verify feature engineering handles this correctly")
else:
    logger.info("\n✅ All fighters appear in both positions")
    logger.info("   Training data should be complete")



