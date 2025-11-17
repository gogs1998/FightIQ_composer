"""Debug why model is so confident on Della Maddalena"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import pickle
import os
import src.data.config
from src.data.data_preprocessing import DataPreprocessor

# Load model
model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
with open(model_path, 'rb') as f:
    model = pickle.load(f)

preprocessor = DataPreprocessor(use_odds_imputation=True)
raw_data = pd.read_csv(config.DATA_PATH)

# Find both fighters' latest fights
della = raw_data[raw_data['f_1_name'] == 'Jack Della Maddalena'].sort_values('event_date')
makhachev = raw_data[raw_data['f_1_name'] == 'Islam Makhachev'].sort_values('event_date')

logger.info("="*80)
logger.info("FIGHTER STATS COMPARISON")
logger.info("="*80)

if len(della) > 0:
    d_latest = della.iloc[-1]
    logger.info("\nJack Della Maddalena (latest fight):")
    logger.info("  Win %: {d_latest.get('f_1_win_pct', 'N/A')}")
    logger.info("  Strikes/min: {d_latest.get('f_1_slpm', 'N/A')}")
    logger.info("  Striking accuracy: {d_latest.get('f_1_str_acc', 'N/A')}")
    logger.info("  Takedown avg: {d_latest.get('f_1_td_avg', 'N/A')}")
    logger.info("  Takedown accuracy: {d_latest.get('f_1_td_acc', 'N/A')}")
    logger.info("  Submission avg: {d_latest.get('f_1_sub_avg', 'N/A')}")

if len(makhachev) > 0:
    m_latest = makhachev.iloc[-1]
    logger.info("\nIslam Makhachev (latest fight):")
    logger.info("  Win %: {m_latest.get('f_1_win_pct', 'N/A')}")
    logger.info("  Strikes/min: {m_latest.get('f_1_slpm', 'N/A')}")
    logger.info("  Striking accuracy: {m_latest.get('f_1_str_acc', 'N/A')}")
    logger.info("  Takedown avg: {m_latest.get('f_1_td_avg', 'N/A')}")
    logger.info("  Takedown accuracy: {m_latest.get('f_1_td_acc', 'N/A')}")
    logger.info("  Submission avg: {m_latest.get('f_1_sub_avg', 'N/A')}")

# Create a test fight
logger.info("\n" + "="*80)
logger.info("CREATING TEST FIGHT")
logger.info("="*80)

if len(della) > 0 and len(makhachev) > 0:
    test_fight = della.iloc[-1].copy()
    test_fight['f_2_name'] = 'Islam Makhachev'
    test_fight['event_date'] = pd.to_datetime('2025-11-15')
    test_fight['event_name'] = 'UFC 322'
    test_fight['f_1_odds'] = 3.15
    test_fight['f_2_odds'] = 1.38
    
    # Copy Makhachev stats
    for col in raw_data.columns:
        if col.startswith('f_2_'):
            base_col = col.replace('f_2_', 'f_1_')
            if base_col in makhachev.iloc[-1].index:
                test_fight[col] = makhachev.iloc[-1][base_col]
    
    # Prepare features
    features_df, _ = preprocessor.prepare_features()
    
    # Find this fight in features
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    features_df['event_date'] = raw_data['event_date']
    
    # Get features for Della Maddalena's latest fight
    della_features = features_df[
        (features_df['event_date'] == della.iloc[-1]['event_date']) &
        (raw_data['f_1_name'] == 'Jack Della Maddalena')
    ]
    
    if len(della_features) > 0:
        logger.info("\nKey features for Della Maddalena:")
        key_features = ['win_pct_diff', 'odds_diff', 'slpm_diff', 'td_avg_diff', 
                        'height_diff', 'reach_diff', 'age_diff']
        for feat in key_features:
            if feat in della_features.columns:
                logger.info("  {feat}: {della_features[feat].iloc[0]}")
    
    # Try to predict
    logger.info("\n" + "="*80)
    logger.info("ATTEMPTING PREDICTION")
    logger.info("="*80)
    
    try:
        # Create fight DataFrame
        test_df = pd.DataFrame([test_fight])
        
        # Get features
        test_features_df, _ = preprocessor.prepare_features()
        
        # Find matching features
        # This is tricky - we need to match by creating a similar fight record
        logger.info("\n⚠️  Note: Prediction uses latest available stats for each fighter")
        logger.info("   This may not reflect current form or recent changes")
        
    except Exception as e:
        logger.info("Error: {e}")
        import traceback
        traceback.print_exc()



