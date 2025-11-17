"""
Explain why the model picked each bet - show actual feature values
FIXED VERSION
"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import pickle
import os
import src.data.config
from src.data.data_preprocessing import DataPreprocessor
from predict_ufc_322 import TransparentPredictor

logger.info("="*80)
logger.info("MODEL REASONING FOR EACH BET")
logger.info("="*80)
logger.info("\nShowing WHY the model picked each bet based on actual features used\n")

# Load predictions
predictions_df = pd.read_csv('results_improved/ufc_322_predictions_manual.csv')

# Get recommended bets
recommended_bets = predictions_df[
    predictions_df['recommendation'].str.contains('BET', na=False) & 
    ~predictions_df['recommendation'].str.contains('NO BET', na=False)
].copy()

logger.info("Analyzing {len(recommended_bets)} recommended bets...\n")

# Initialize predictor
predictor = TransparentPredictor()

# Load UFC 322 fights
from predict_ufc_322_manual import UFC_322_FIGHTS

# Track which fights had real odds
fights_with_real_odds = {}
for fight_dict in UFC_322_FIGHTS:
    key = (fight_dict['f_1_name'], fight_dict['f_2_name'])
    has_real_odds = 'f_1_odds' in fight_dict and 'f_2_odds' in fight_dict
    fights_with_real_odds[key] = has_real_odds

# Add manual fights
manual_fights = predictor.add_manual_fights(UFC_322_FIGHTS)

# Get feature importances
model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
with open(model_path, 'rb') as f:
    model = pickle.load(f)

# Try to get feature importances
feature_importance = None
if hasattr(model, 'feature_importances_'):
    # Get feature names
    features_df, _ = predictor.preprocessor.prepare_features()
    selector_path = f'{config.RESULTS_DIR}/feature_selector.pkl'
    if os.path.exists(selector_path):
        with open(selector_path, 'rb') as f:
            feature_selector = pickle.load(f)
        # Get selected feature names
        all_features = [c for c in features_df.columns if c != 'event_date']
        selected_mask = feature_selector.get_support()
        if len(selected_mask) == len(all_features):
            selected_features = [f for f, selected in zip(all_features, selected_mask) if selected]
            feature_importance = pd.DataFrame({
                'feature': selected_features,
                'importance': model.feature_importances_
            }).sort_values('importance', ascending=False)

for idx, bet in recommended_bets.iterrows():
    f1_name = bet['fighter_1']
    f2_name = bet['fighter_2']
    predicted = bet['predicted_winner']
    confidence = bet['confidence']
    recommendation = bet['recommendation']
    prob_f1 = bet['prob_f1_win']
    prob_f2 = bet['prob_f2_win']
    
    logger.info("="*80)
    logger.info("FIGHT: {f1_name} vs {f2_name}")
    logger.info("="*80)
    logger.info("Predicted Winner: {predicted}")
    logger.info("Confidence: {confidence:.1%}")
    logger.info("Model Probabilities: {f1_name} {prob_f1:.1%}, {f2_name} {prob_f2:.1%}")
    logger.info("Recommendation: {recommendation}")
    logger.info("Market Odds: {f1_name} {bet['f1_odds']:.2f}, {f2_name} {bet['f2_odds']:.2f}")
    
    # Find the fight in manual_fights
    fight_match = manual_fights[
        (manual_fights['f_1_name'] == f1_name) & 
        (manual_fights['f_2_name'] == f2_name)
    ]
    
    if len(fight_match) > 0:
        fight = fight_match.iloc[0]
        
        # Get prediction with features
        try:
            pred = predictor.predict_fight(fight)
            
            # Get feature values
            feature_values = pred.get('feature_values', {})
            
            logger.info("\nKEY FEATURES THE MODEL USED:")
            logger.info("-"*80)
            
            # Win percentage
            if 'win_pct_diff' in feature_values and feature_values['win_pct_diff'] is not None:
                win_pct_diff = feature_values['win_pct_diff']
                if predicted == f1_name and win_pct_diff > 0:
                    logger.info("✅ Win %: {f1_name} has {win_pct_diff:.1%} higher career win %")
                elif predicted == f2_name and win_pct_diff < 0:
                    logger.info("✅ Win %: {f2_name} has {abs(win_pct_diff):.1%} higher career win %")
                else:
                    logger.info("⚠️  Win %: {f1_name} {win_pct_diff:+.1%} vs {f2_name}")
            
            # Striking
            if 'slpm_diff' in feature_values and feature_values['slpm_diff'] is not None:
                slpm_diff = feature_values['slpm_diff']
                if slpm_diff > 0:
                    logger.info("✅ Striking Volume: {f1_name} strikes {slpm_diff:.2f} more per minute")
                else:
                    logger.info("✅ Striking Volume: {f2_name} strikes {abs(slpm_diff):.2f} more per minute")
            
            if 'str_acc_diff' in feature_values and feature_values['str_acc_diff'] is not None:
                str_acc_diff = feature_values['str_acc_diff']
                if str_acc_diff > 0:
                    logger.info("✅ Striking Accuracy: {f1_name} {str_acc_diff:.1%} more accurate")
                else:
                    logger.info("✅ Striking Accuracy: {f2_name} {abs(str_acc_diff):.1%} more accurate")
            
            # Grappling
            if 'td_avg_diff' in feature_values and feature_values['td_avg_diff'] is not None:
                td_diff = feature_values['td_avg_diff']
                if td_diff > 0:
                    logger.info("✅ Takedowns: {f1_name} averages {td_diff:.2f} more takedowns per fight")
                else:
                    logger.info("✅ Takedowns: {f2_name} averages {abs(td_diff):.2f} more takedowns per fight")
            
            # Physical
            if 'height_diff' in feature_values and feature_values['height_diff'] is not None:
                height_diff = feature_values['height_diff']
                if height_diff > 0:
                    logger.info("✅ Height: {f1_name} is {height_diff:.1f}cm taller")
                elif height_diff < 0:
                    logger.info("✅ Height: {f2_name} is {abs(height_diff):.1f}cm taller")
            
            if 'reach_diff' in feature_values and feature_values['reach_diff'] is not None:
                reach_diff = feature_values['reach_diff']
                if reach_diff > 0:
                    logger.info("✅ Reach: {f1_name} has {reach_diff:.1f}cm longer reach")
                elif reach_diff < 0:
                    logger.info("✅ Reach: {f2_name} has {abs(reach_diff):.1f}cm longer reach")
            
            # Age
            if 'age_diff' in feature_values and feature_values['age_diff'] is not None:
                age_diff = feature_values['age_diff']
                if age_diff < 0:
                    logger.info("✅ Age: {f1_name} is {abs(age_diff):.1f} years younger")
                elif age_diff > 0:
                    logger.info("✅ Age: {f2_name} is {age_diff:.1f} years younger")
            
            # Experience
            if 'experience_diff' in feature_values and feature_values['experience_diff'] is not None:
                exp_diff = feature_values['experience_diff']
                if exp_diff > 0:
                    logger.info("✅ Experience: {f1_name} has {exp_diff:.0f} more career fights")
                elif exp_diff < 0:
                    logger.info("✅ Experience: {f2_name} has {abs(exp_diff):.0f} more career fights")
            
            # Odds
            if 'odds_diff' in feature_values and feature_values['odds_diff'] is not None:
                odds_diff = feature_values['odds_diff']
                if odds_diff < 0:
                    logger.info("✅ Market Odds: {f1_name} is favorite (odds {bet['f1_odds']:.2f} vs {bet['f2_odds']:.2f})")
                else:
                    logger.info("✅ Market Odds: {f2_name} is favorite (odds {bet['f2_odds']:.2f} vs {bet['f1_odds']:.2f})")
            
            # Model's reasoning
            logger.info("\nMODEL'S REASONING:")
            logger.info("-"*80)
            
            if predicted == f1_name:
                logger.info("The model predicts {f1_name} wins because:")
                logger.info("  - Model gives {f1_name} {prob_f1:.1%} probability of winning")
                logger.info("  - Market odds imply {f1_name} has {1/(bet['f1_odds']+1):.1%} chance")
                logger.info("  - Model sees {prob_f1 - (1/(bet['f1_odds']+1)):.1%} more value than market")
            else:
                logger.info("The model predicts {f2_name} wins because:")
                logger.info("  - Model gives {f2_name} {prob_f2:.1%} probability of winning")
                logger.info("  - Market odds imply {f2_name} has {1/(bet['f2_odds']+1):.1%} chance")
                logger.info("  - Model sees {prob_f2 - (1/(bet['f2_odds']+1)):.1%} more value than market")
            
            # Show top features if available
            if feature_importance is not None:
                logger.info("\nTOP CONTRIBUTING FEATURES:")
                logger.info("-"*80)
                top_5 = feature_importance.head(5)
                for _, feat_row in top_5.iterrows():
                    feat_name = feat_row['feature']
                    if feat_name in feature_values and feature_values[feat_name] is not None:
                        feat_value = feature_values[feat_name]
                        importance = feat_row['importance']
                        logger.info("  {feat_name}: {feat_value:.4f} (importance: {importance:.4f})")
            
        except Exception as e:
            logger.info("⚠️  Could not extract features: {e}")
            import traceback
            traceback.print_exc()
    
    print()

logger.info("="*80)
logger.info("SUMMARY")
logger.info("="*80)
logger.info("\nThese are the ACTUAL features the model used to make each prediction.")
logger.info("The model combines all these factors using learned weights to determine the winner.")
logger.info("\nThe model considers:")
logger.info("  - Career statistics (win %, strikes, takedowns, accuracy)")
logger.info("  - Physical attributes (height, reach, weight)")
logger.info("  - Experience and age")
logger.info("  - Betting odds (market consensus)")
logger.info("  - Feature interactions (combinations of above)")
logger.info("  - Polynomial features (non-linear relationships)")



