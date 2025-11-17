"""
Get top 50 features from trained models
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import pickle
import os
import config
import numpy as np


def get_top_50_features():
    """Extract top 50 features from the best base model"""
    logger.info("="*80)
    logger.info("TOP 50 FEATURES")
    logger.info("="*80)
    
    # Load preprocessor to get feature names
    preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
    if not os.path.exists(preprocessor_path):
        logger.info("Preprocessor not found!")
        return None
    
    with open(preprocessor_path, 'rb') as f:
        preprocessor = pickle.load(f)
    
    # Load raw data and prepare features
    import pandas as pd
    raw_data = pd.read_csv(config.DATA_PATH)
    features_df, _ = preprocessor.prepare_features()
    
    # Apply feature selection if used
    selector_path = f'{config.RESULTS_DIR}/feature_selector.pkl'
    if os.path.exists(selector_path):
        with open(selector_path, 'rb') as f:
            feature_selector = pickle.load(f)
        # Get feature names before selection
        all_features = [col for col in features_df.columns if col != 'event_date']
        # Apply selection mask
        selected_features = [all_features[i] for i in range(len(all_features)) 
                           if i < len(feature_selector.get_support()) and feature_selector.get_support()[i]]
    else:
        selected_features = [col for col in features_df.columns if col != 'event_date']
    
    # Try to load XGBoost model for feature importance
    xgb_path = f'{config.RESULTS_DIR}/best_model_xgboost.pkl'
    if os.path.exists(xgb_path):
        with open(xgb_path, 'rb') as f:
            xgb_model = pickle.load(f)
        
        if hasattr(xgb_model, 'feature_importances_'):
            # Match features to importance
            feature_names = selected_features[:len(xgb_model.feature_importances_)]
            
            importance_df = pd.DataFrame({
                'feature': feature_names,
                'importance': xgb_model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            top_50 = importance_df.head(50)
            
            logger.info("\nTop 50 Features (from XGBoost):")
            logger.info("="*80)
            logger.info("{'Rank':<6} {'Feature':<45} {'Importance':<15}")
            logger.info("-"*80)
            
            for idx, (_, row) in enumerate(top_50.iterrows(), 1):
                logger.info("{idx:<6} {row['feature']:<45} {row['importance']:<15.6f}")
            
            # Save
            output_path = f'{config.RESULTS_DIR}/top_50_features.csv'
            top_50.to_csv(output_path, index=False)
            logger.info("\n✅ Saved to: {output_path}")
            
            return top_50
    
    logger.info("Could not extract feature importance. XGBoost model not found.")
    return None


if __name__ == "__main__":
    get_top_50_features()

