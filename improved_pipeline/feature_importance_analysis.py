"""
Extract and display top 50 features from the best model
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import pickle
import os
import config
from model_training import ModelTrainer


def get_top_features(n=50):
    """Get top N features from the best model"""
    logger.info("="*80)
    logger.info("TOP {n} FEATURES ANALYSIS")
    logger.info("="*80)
    
    # Load results summary
    results_path = f'{config.RESULTS_DIR}/results_summary.json'
    if not os.path.exists(results_path):
        logger.info("Results summary not found. Please run main_pipeline.py first.")
        return None
    
    import json
    with open(results_path, 'r') as f:
        results = json.load(f)
    
    best_model_name = results.get('best_model', 'stacking')
    
    # For stacking, we need to get feature importance from base models
    # Load the model trainer to get feature importance
    model_path = f'{config.RESULTS_DIR}/best_model_{best_model_name}.pkl'
    if not os.path.exists(model_path):
        logger.info("Model not found: {model_path}")
        return None
    
    # Try to get feature importance from base models
    # Stacking doesn't have direct feature importance, so use XGBoost
    xgb_model_path = f'{config.RESULTS_DIR}/best_model_xgboost.pkl'
    if os.path.exists(xgb_model_path):
        with open(xgb_model_path, 'rb') as f:
            xgb_model = pickle.load(f)
        
        # Get feature names from preprocessor
        preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
        with open(preprocessor_path, 'rb') as f:
            preprocessor = pickle.load(f)
        
        # Load data to get feature names
        import pandas as pd
        raw_data = pd.read_csv(config.DATA_PATH)
        features_df, _ = preprocessor.prepare_features()
        
        # Apply feature selection if used
        selector_path = f'{config.RESULTS_DIR}/feature_selector.pkl'
        if os.path.exists(selector_path):
            with open(selector_path, 'rb') as f:
                feature_selector = pickle.load(f)
            selected_features = features_df.columns[feature_selector.get_support()].tolist()
        else:
            selected_features = features_df.columns.tolist()
        
        # Get feature importance
        if hasattr(xgb_model, 'feature_importances_'):
            importance_df = pd.DataFrame({
                'feature': selected_features[:len(xgb_model.feature_importances_)],
                'importance': xgb_model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            top_n = importance_df.head(n)
            
            logger.info("\nTop {n} Features (from XGBoost base model):")
            logger.info("="*80)
            logger.info("{'Rank':<6} {'Feature':<40} {'Importance':<15}")
            logger.info("-"*80)
            
            for idx, (_, row) in enumerate(top_n.iterrows(), 1):
                logger.info("{idx:<6} {row['feature']:<40} {row['importance']:<15.6f}")
            
            # Save to CSV
            output_path = f'{config.RESULTS_DIR}/top_{n}_features.csv'
            top_n.to_csv(output_path, index=False)
            logger.info("\nSaved to: {output_path}")
            
            return top_n
    else:
        logger.info("XGBoost model not found. Cannot extract feature importance.")
        return None


if __name__ == "__main__":
    top_features = get_top_features(50)

