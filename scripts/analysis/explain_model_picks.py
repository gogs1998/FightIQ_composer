"""
Explain why the model picked each bet - show actual feature values
"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import pickle
import os
import src.data.config
from src.data.data_preprocessing import DataPreprocessor

logger.info("="*80)
logger.info("MODEL REASONING FOR EACH BET")
logger.info("="*80)

# Load model and preprocessor
model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
with open(model_path, 'rb') as f:
    model = pickle.load(f)

preprocessor = DataPreprocessor(use_odds_imputation=True)

# Load predictions
predictions_df = pd.read_csv('results_improved/ufc_322_predictions_manual.csv')

# Get recommended bets
recommended_bets = predictions_df[
    predictions_df['recommendation'].str.contains('BET', na=False) & 
    ~predictions_df['recommendation'].str.contains('NO BET', na=False)
].copy()

logger.info("\nAnalyzing {len(recommended_bets)} recommended bets...\n")

# Load raw data to recreate fights
raw_data = pd.read_csv(config.DATA_PATH)
raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])

# Get feature names
features_df, _ = preprocessor.prepare_features()
selector_path = f'{config.RESULTS_DIR}/feature_selector.pkl'
if os.path.exists(selector_path):
    with open(selector_path, 'rb') as f:
        feature_selector = pickle.load(f)
    selected_features = features_df.columns[feature_selector.get_support()].tolist()
else:
    selected_features = [c for c in features_df.columns if c != 'event_date']

# Get feature importances from model
if hasattr(model, 'feature_importances_'):
    feature_importance = pd.DataFrame({
        'feature': selected_features,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
else:
    # Try to get from base models
    feature_importance = None

for idx, bet in recommended_bets.iterrows():
    f1_name = bet['fighter_1']
    f2_name = bet['fighter_2']
    predicted = bet['predicted_winner']
    confidence = bet['confidence']
    recommendation = bet['recommendation']
    
    logger.info("="*80)
    logger.info("FIGHT: {f1_name} vs {f2_name}")
    logger.info("="*80)
    logger.info("Predicted Winner: {predicted}")
    logger.info("Confidence: {confidence:.1%}")
    logger.info("Recommendation: {recommendation}")
    logger.info("Odds: {f1_name} {bet['f1_odds']:.2f}, {f2_name} {bet['f2_odds']:.2f}")
    
    # Find the fight in raw data to get feature values
    # We need to recreate the fight to get features
    f1_matches = raw_data[
        (raw_data['f_1_name'] == f1_name) | 
        (raw_data['f_2_name'] == f1_name)
    ]
    f2_matches = raw_data[
        (raw_data['f_1_name'] == f2_name) | 
        (raw_data['f_2_name'] == f2_name)
    ]
    
    if len(f1_matches) > 0 and len(f2_matches) > 0:
        # Create test fight
        test_fight = f1_matches.sort_values('event_date').iloc[-1].copy()
        test_fight['f_1_name'] = f1_name
        test_fight['f_2_name'] = f2_name
        test_fight['event_date'] = pd.to_datetime('2025-11-15')
        test_fight['f_1_odds'] = bet['f1_odds']
        test_fight['f_2_odds'] = bet['f2_odds']
        
        # Copy f2 stats
        f2_latest = f2_matches.sort_values('event_date').iloc[-1]
        f2_was_f1 = f2_latest['f_1_name'] == f2_name
        
        for col in raw_data.columns:
            if col.startswith('f_2_'):
                base_col = col.replace('f_2_', 'f_1_')
                if f2_was_f1:
                    if base_col in f2_latest.index:
                        test_fight[col] = f2_latest[base_col]
                else:
                    if col in f2_latest.index:
                        test_fight[col] = f2_latest[col]
        
        # Add to dataset temporarily
        raw_with_fight = pd.concat([raw_data, pd.DataFrame([test_fight])], ignore_index=True)
        preprocessor.raw_data = raw_with_fight
        
        # Get features
        features_df_new, _ = preprocessor.prepare_features()
        test_features = features_df_new.iloc[[-1]].drop(columns=['event_date'], errors='ignore')
        
        # Handle missing values
        test_features = preprocessor.handle_missing_values(
            test_features, test_features, test_features
        )[0]
        
        # Apply feature selection
        if os.path.exists(selector_path):
            with open(selector_path, 'rb') as f:
                feature_selector = pickle.load(f)
            selected_features_actual = test_features.columns[feature_selector.get_support()].tolist()
            test_features = test_features[selected_features_actual]
        
        # Get key features
        logger.info("\nKEY FEATURES THE MODEL USED:")
        logger.info("-"*80)
        
        # Win percentage
        if 'win_pct_diff' in test_features.columns:
            win_pct_diff = test_features['win_pct_diff'].iloc[0]
            if predicted == f1_name:
                logger.info("✅ Win % Advantage: {f1_name} has {abs(win_pct_diff):.1%} higher win %")
            else:
                logger.info("✅ Win % Advantage: {f2_name} has {abs(win_pct_diff):.1%} higher win %")
        
        # Striking
        if 'slpm_diff' in test_features.columns:
            slpm_diff = test_features['slpm_diff'].iloc[0]
            if slpm_diff > 0:
                logger.info("✅ Striking Volume: {f1_name} strikes {slpm_diff:.2f} more per minute")
            else:
                logger.info("✅ Striking Volume: {f2_name} strikes {abs(slpm_diff):.2f} more per minute")
        
        if 'str_acc_diff' in test_features.columns:
            str_acc_diff = test_features['str_acc_diff'].iloc[0]
            if str_acc_diff > 0:
                logger.info("✅ Striking Accuracy: {f1_name} {str_acc_diff:.1%} more accurate")
            else:
                logger.info("✅ Striking Accuracy: {f2_name} {abs(str_acc_diff):.1%} more accurate")
        
        # Grappling
        if 'td_avg_diff' in test_features.columns:
            td_diff = test_features['td_avg_diff'].iloc[0]
            if td_diff > 0:
                logger.info("✅ Takedowns: {f1_name} averages {td_diff:.2f} more takedowns per fight")
            else:
                logger.info("✅ Takedowns: {f2_name} averages {abs(td_diff):.2f} more takedowns per fight")
        
        # Physical
        if 'height_diff' in test_features.columns:
            height_diff = test_features['height_diff'].iloc[0]
            if height_diff > 0:
                logger.info("✅ Height: {f1_name} is {height_diff:.1f}cm taller")
            else:
                logger.info("✅ Height: {f2_name} is {abs(height_diff):.1f}cm taller")
        
        if 'reach_diff' in test_features.columns:
            reach_diff = test_features['reach_diff'].iloc[0]
            if reach_diff > 0:
                logger.info("✅ Reach: {f1_name} has {reach_diff:.1f}cm longer reach")
            else:
                logger.info("✅ Reach: {f2_name} has {abs(reach_diff):.1f}cm longer reach")
        
        # Age/Experience
        if 'age_diff' in test_features.columns:
            age_diff = test_features['age_diff'].iloc[0]
            if age_diff < 0:
                logger.info("✅ Age Advantage: {f1_name} is {abs(age_diff):.1f} years younger")
            else:
                logger.info("✅ Age Advantage: {f2_name} is {age_diff:.1f} years younger")
        
        if 'experience_diff' in test_features.columns:
            exp_diff = test_features['experience_diff'].iloc[0]
            if exp_diff > 0:
                logger.info("✅ Experience: {f1_name} has {exp_diff:.0f} more fights")
            else:
                logger.info("✅ Experience: {f2_name} has {abs(exp_diff):.0f} more fights")
        
        # Odds (if available)
        if 'odds_diff' in test_features.columns:
            odds_diff = test_features['odds_diff'].iloc[0]
            if odds_diff < 0:
                logger.info("✅ Market Odds: {f1_name} is favorite (lower odds)")
            else:
                logger.info("✅ Market Odds: {f2_name} is favorite (lower odds)")
        
        # Get top contributing features
        if feature_importance is not None:
            logger.info("\nTOP CONTRIBUTING FEATURES FOR THIS PREDICTION:")
            logger.info("-"*80)
            
            # Get feature values for top features
            top_features = feature_importance.head(10)
            for _, feat_row in top_features.iterrows():
                feat_name = feat_row['feature']
                if feat_name in test_features.columns:
                    feat_value = test_features[feat_name].iloc[0]
                    importance = feat_row['importance']
                    
                    # Interpret the value
                    if 'diff' in feat_name:
                        if feat_value > 0:
                            direction = f"{f1_name} advantage"
                        else:
                            direction = f"{f2_name} advantage"
                        logger.info("  {feat_name}: {feat_value:.4f} ({direction}) - Importance: {importance:.4f}")
                    else:
                        logger.info("  {feat_name}: {feat_value:.4f} - Importance: {importance:.4f}")
        
        print()
    
    else:
        logger.info("⚠️  Could not recreate fight for feature analysis")

logger.info("\n" + "="*80)
logger.info("SUMMARY")
logger.info("="*80)
logger.info("\nThese are the ACTUAL features the model used to make each prediction.")
logger.info("The model combines all these factors to determine the winner.")
logger.info("\nKey factors the model considers:")
logger.info("  - Win percentage (career record)")
logger.info("  - Striking stats (volume, accuracy)")
logger.info("  - Grappling stats (takedowns)")
logger.info("  - Physical attributes (height, reach)")
logger.info("  - Experience and age")
logger.info("  - Betting odds (market consensus)")
logger.info("  - Feature interactions (combinations of above)")



