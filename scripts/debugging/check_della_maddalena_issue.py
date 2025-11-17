"""Check why Della Maddalena prediction is so high"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import pickle
import os
import src.data.config
from src.data.data_preprocessing import DataPreprocessor

logger.info("="*80)
logger.info("INVESTIGATING DELLA MADDALENA PREDICTION")
logger.info("="*80)

# Load data
raw_data = pd.read_csv(config.DATA_PATH)
raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])

# Find both fighters
della = raw_data[
    (raw_data['f_1_name'] == 'Jack Della Maddalena') | 
    (raw_data['f_2_name'] == 'Jack Della Maddalena')
].sort_values('event_date')

makhachev = raw_data[
    (raw_data['f_1_name'] == 'Islam Makhachev') | 
    (raw_data['f_2_name'] == 'Islam Makhachev')
].sort_values('event_date')

logger.info("\nDella Maddalena fights in dataset: {len(della)}")
logger.info("Makhachev fights in dataset: {len(makhachev)}")

# Check their latest fights
if len(della) > 0:
    d_latest = della.iloc[-1]
    logger.info("\nDella Maddalena latest fight: {d_latest['event_date']}")
    logger.info("  Opponent: {d_latest['f_2_name'] if d_latest['f_1_name'] == 'Jack Della Maddalena' else d_latest['f_1_name']}")
    logger.info("  Result: {d_latest.get('winner', 'N/A')}")

if len(makhachev) > 0:
    m_latest = makhachev.iloc[-1]
    logger.info("\nMakhachev latest fight: {m_latest['event_date']}")
    logger.info("  Opponent: {m_latest['f_2_name'] if m_latest['f_1_name'] == 'Islam Makhachev' else m_latest['f_1_name']}")
    logger.info("  Result: {m_latest.get('winner', 'N/A')}")

# Check if model is using outdated data
logger.info("\n" + "="*80)
logger.info("POTENTIAL ISSUE")
logger.info("="*80)
logger.info("⚠️  The model uses each fighter's LATEST fight stats from the dataset.")
logger.info("   If Della Maddalena's latest fight was a dominant win,")
logger.info("   and Makhachev's latest fight was closer or a loss,")
logger.info("   the model might overestimate Della Maddalena's chances.")
logger.info("\n⚠️  94.7% confidence on an underdog is SUSPICIOUS.")
logger.info("   This suggests:")
logger.info("   1. Model might be using outdated/biased stats")
logger.info("   2. Model might not be properly weighting odds")
logger.info("   3. Data might not reflect current form")
logger.info("\n⚠️  RECOMMENDATION: Be VERY skeptical of this prediction.")
logger.info("   Makhachev is a -265 favorite for a reason.")
logger.info("   The model's 94.7% confidence contradicts market odds significantly.")

# Check what the odds difference feature would be
logger.info("\n" + "="*80)
logger.info("ODDS ANALYSIS")
logger.info("="*80)
logger.info("Market odds:")
logger.info("  Della Maddalena: 3.15 (+215)")
logger.info("  Makhachev: 1.38 (-265)")
logger.info("\nImplied probabilities:")
logger.info("  Della Maddalena: {1/(3.15+1):.1%}")
logger.info("  Makhachev: {1/(1.38+1):.1%}")
logger.info("\nModel prediction:")
logger.info("  Della Maddalena: 94.7%")
logger.info("  Makhachev: 5.3%")
logger.info("\n⚠️  HUGE DISCREPANCY!")
logger.info("   Market: Makhachev 72% favorite")
logger.info("   Model: Della Maddalena 94.7% favorite")
logger.info("   This is a RED FLAG - model may be broken for this fight.")



