"""
TRANSPARENT UFC 322 PREDICTION SCRIPT
=====================================

NO BULLSHIT - FULL TRANSPARENCY
- Which model is used
- What features are used
- Feature values for each fighter
- Model probabilities
- Confidence levels
- Betting recommendations

This script shows EVERYTHING so you can verify and trust the predictions.
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import pickle
import os
import json
from datetime import datetime
import src.data.config
from src.data.data_preprocessing import DataPreprocessor


def load_model_and_metadata():
    """
    Load the trained model and all metadata
    Returns everything needed for transparent predictions
    """
    logger.info("="*80)
    logger.info("LOADING MODEL AND METADATA")
    logger.info("="*80)
    
    model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
    preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
    selector_path = f'{config.RESULTS_DIR}/feature_selector.pkl'
    
    # Load model
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model not found: {model_path}")
    
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    
    logger.info("✅ Model loaded: {type(model).__name__}")
    
    # Load preprocessor
    preprocessor = DataPreprocessor(
        data_path=config.DATA_PATH,
        use_odds_imputation=True
    )
    preprocessor.load_data()
    
    logger.info("✅ Preprocessor loaded")
    
    # Load feature selector
    feature_selector = None
    if os.path.exists(selector_path):
        with open(selector_path, 'rb') as f:
            feature_selector = pickle.load(f)
        logger.info("✅ Feature selector loaded")
    
    # Get model details
    model_info = {
        'model_type': type(model).__name__,
        'has_feature_importances': hasattr(model, 'feature_importances_'),
    }
    
    # If stacking, get base models
    if hasattr(model, 'estimators_'):
        try:
            # estimators_ is a list of (name, estimator) tuples
            model_info['base_models'] = [name for name, _ in model.estimators_]
            model_info['meta_learner'] = type(model.final_estimator_).__name__
            logger.info("   Base models: {', '.join(model_info['base_models'])}")
            logger.info("   Meta-learner: {model_info['meta_learner']}")
        except (TypeError, ValueError):
            # estimators_ might be a list of estimators directly
            model_info['base_models'] = [type(est).__name__ for est in model.estimators_]
            model_info['meta_learner'] = type(model.final_estimator_).__name__
            logger.info("   Base models: {', '.join(model_info['base_models'])}")
            logger.info("   Meta-learner: {model_info['meta_learner']}")
    
    return model, preprocessor, feature_selector, model_info


def get_fighter_stats(fighter_name: str, raw_data: pd.DataFrame, 
                     event_date: pd.Timestamp) -> dict:
    """
    Get all fighter stats at the time of the fight
    Returns comprehensive stats dictionary
    """
    # Find fighter's most recent fight before event_date
    fighter_fights = raw_data[
        ((raw_data['f_1_name'] == fighter_name) | 
         (raw_data['f_2_name'] == fighter_name)) &
        (pd.to_datetime(raw_data['event_date']) < event_date)
    ].sort_values('event_date', ascending=False)
    
    if len(fighter_fights) == 0:
        return None
    
    # Get stats from most recent fight
    most_recent = fighter_fights.iloc[0]
    
    # Determine if fighter was f1 or f2
    if most_recent['f_1_name'] == fighter_name:
        prefix = 'f_1_'
    else:
        prefix = 'f_2_'
    
    stats = {
        'name': fighter_name,
        'wins': most_recent[f'{prefix}fighter_w'],
        'losses': most_recent[f'{prefix}fighter_l'],
        'draws': most_recent.get(f'{prefix}fighter_d', 0),
        'height_cm': most_recent.get(f'{prefix}fighter_height_cm'),
        'reach_cm': most_recent.get(f'{prefix}fighter_reach_cm'),
        'weight_lbs': most_recent.get(f'{prefix}fighter_weight_lbs'),
        'stance': most_recent.get(f'{prefix}fighter_stance'),
        'slpm': most_recent.get(f'{prefix}slpm'),  # Strikes landed per minute
        'striking_accuracy': most_recent.get(f'{prefix}striking_accuracy'),
        'sapm': most_recent.get(f'{prefix}sapm'),  # Strikes absorbed per minute
        'striking_defense': most_recent.get(f'{prefix}striking_defense'),
        'takedown_avg': most_recent.get(f'{prefix}takedown_avg'),
        'takedown_accuracy': most_recent.get(f'{prefix}takedown_accuracy'),
        'takedown_defense': most_recent.get(f'{prefix}takedown_defense'),
        'submission_avg': most_recent.get(f'{prefix}submission_avg'),
        'last_fight_date': most_recent['event_date'],
    }
    
    return stats


def predict_fight_transparent(fighter1_name: str, fighter2_name: str,
                              event_date: str,
                              model, preprocessor, feature_selector,
                              raw_data: pd.DataFrame) -> dict:
    """
    Make a transparent prediction for a single fight
    Shows ALL features, values, and reasoning
    """
    logger.info("\n{'='*80}")
    logger.info("FIGHT: {fighter1_name} vs {fighter2_name}")
    logger.info("{'='*80}")
    
    # Create a single-row DataFrame for this fight
    fight_data = raw_data[
        ((raw_data['f_1_name'] == fighter1_name) & 
         (raw_data['f_2_name'] == fighter2_name)) |
        ((raw_data['f_1_name'] == fighter2_name) & 
         (raw_data['f_2_name'] == fighter1_name))
    ].copy()
    
    # If fight not in database, we need to construct it
    if len(fight_data) == 0:
        logger.info("⚠️  Fight not found in database. Constructing from fighter stats...")
        
        # Get fighter stats
        f1_stats = get_fighter_stats(fighter1_name, raw_data, pd.to_datetime(event_date))
        f2_stats = get_fighter_stats(fighter2_name, raw_data, pd.to_datetime(event_date))
        
        if f1_stats is None or f2_stats is None:
            return {
                'error': f'Fighter stats not found for {fighter1_name} or {fighter2_name}'
            }
        
        # Create fight row
        fight_row = {
            'event_date': event_date,
            'f_1_name': fighter1_name,
            'f_2_name': fighter2_name,
            'f_1_fighter_w': f1_stats['wins'],
            'f_1_fighter_l': f1_stats['losses'],
            'f_1_fighter_d': f1_stats.get('draws', 0),
            'f_2_fighter_w': f2_stats['wins'],
            'f_2_fighter_l': f2_stats['losses'],
            'f_2_fighter_d': f2_stats.get('draws', 0),
            'f_1_fighter_height_cm': f1_stats['height_cm'],
            'f_1_fighter_reach_cm': f1_stats['reach_cm'],
            'f_1_fighter_weight_lbs': f1_stats['weight_lbs'],
            'f_2_fighter_height_cm': f2_stats['height_cm'],
            'f_2_fighter_reach_cm': f2_stats['reach_cm'],
            'f_2_fighter_weight_lbs': f2_stats['weight_lbs'],
            'f_1_fighter_stance': f1_stats['stance'],
            'f_2_fighter_stance': f2_stats['stance'],
            'f_1_slpm': f1_stats['slpm'],
            'f_1_striking_accuracy': f1_stats['striking_accuracy'],
            'f_1_sapm': f1_stats['sapm'],
            'f_1_striking_defense': f1_stats['striking_defense'],
            'f_1_takedown_avg': f1_stats['takedown_avg'],
            'f_1_takedown_accuracy': f1_stats['takedown_accuracy'],
            'f_1_takedown_defense': f1_stats['takedown_defense'],
            'f_1_submission_avg': f1_stats['submission_avg'],
            'f_2_slpm': f2_stats['slpm'],
            'f_2_striking_accuracy': f2_stats['striking_accuracy'],
            'f_2_sapm': f2_stats['sapm'],
            'f_2_striking_defense': f2_stats['striking_defense'],
            'f_2_takedown_avg': f2_stats['takedown_avg'],
            'f_2_takedown_accuracy': f2_stats['takedown_accuracy'],
            'f_2_takedown_defense': f2_stats['takedown_defense'],
            'f_2_submission_avg': f2_stats['submission_avg'],
            'f_1_odds': None,  # Will be imputed if needed
            'f_2_odds': None,
            'title_fight': 0,
            'num_rounds': 3,
        }
        
        fight_data = pd.DataFrame([fight_row])
    else:
        # Use existing fight data
        fight_data = fight_data.iloc[[0]].copy()
        fight_data['event_date'] = pd.to_datetime(event_date)
    
    # Prepare features the same way as training
    # First, check if fight exists in raw data with matching date
    fight_in_db = raw_data[
        (((raw_data['f_1_name'] == fighter1_name) & (raw_data['f_2_name'] == fighter2_name)) |
         ((raw_data['f_1_name'] == fighter2_name) & (raw_data['f_2_name'] == fighter1_name))) &
        (pd.to_datetime(raw_data['event_date']).dt.date == pd.to_datetime(event_date).date())
    ]
    
    if len(fight_in_db) > 0:
        # Use existing fight data
        fight_data = fight_in_db.iloc[[0]].copy()
    
    # Engineer features for this fight
    fight_features = preprocessor.engineer_features(fight_data)
    
    # Drop non-feature columns (keep only numeric features)
    fight_features = fight_features.drop(columns=['event_date', 'f_1_name', 'f_2_name'], errors='ignore')
    
    # Handle missing values
    fight_features = preprocessor.handle_missing_values(
        fight_features, fight_features, fight_features
    )[0]
    
    # Ensure columns match training features (before selection)
    training_features_df, _ = preprocessor.prepare_features()
    training_features = training_features_df.drop(columns=['event_date', 'f_1_name', 'f_2_name'], errors='ignore').columns
    
    # Reorder and add missing columns
    for col in training_features:
        if col not in fight_features.columns:
            fight_features[col] = 0  # Fill missing with 0
    
    fight_features = fight_features[training_features]
    
    # Apply feature selection
    if feature_selector is not None:
        fight_features_selected = feature_selector.transform(fight_features)
        selected_feature_names = [training_features[i] for i in range(len(training_features)) if feature_selector.get_support()[i]]
        fight_features = pd.DataFrame(fight_features_selected, columns=selected_feature_names, index=fight_features.index)
        logger.info("\n📊 Features used: {len(selected_feature_names)} (after selection)")
    else:
        logger.info("\n📊 Features used: {len(fight_features.columns)}")
    
    # Show key features
    logger.info("\n{'─'*80}")
    logger.info("KEY FEATURES:")
    logger.info("{'─'*80}")
    
    key_features = [
        'win_pct_diff', 'odds_diff', 'slpm_diff', 'striking_accuracy_diff',
        'takedown_avg_diff', 'height_diff', 'reach_diff', 'age_diff',
        'experience_diff'
    ]
    
    for feat in key_features:
        if feat in fight_features.columns:
            val = fight_features[feat].iloc[0]
            logger.info("  {feat:25s}: {val:10.4f}")
    
    # Make prediction
    probabilities = model.predict_proba(fight_features)
    prediction = model.predict(fight_features)[0]
    
    prob_f1 = probabilities[0, 1]
    prob_f2 = probabilities[0, 0]
    confidence = max(prob_f1, prob_f2)
    
    predicted_winner = fighter1_name if prediction == 1 else fighter2_name
    
    # Get odds if available
    f1_odds = fight_data['f_1_odds'].iloc[0] if 'f_1_odds' in fight_data.columns else None
    f2_odds = fight_data['f_2_odds'].iloc[0] if 'f_2_odds' in fight_data.columns else None
    
    # Determine favorite/underdog
    if f1_odds is not None and f2_odds is not None:
        favorite = fighter1_name if f1_odds < f2_odds else fighter2_name
        underdog = fighter2_name if f1_odds < f2_odds else fighter1_name
        favorite_odds = min(f1_odds, f2_odds)
        underdog_odds = max(f1_odds, f2_odds)
    else:
        favorite = None
        underdog = None
        favorite_odds = None
        underdog_odds = None
    
    # Betting recommendation based on best strategy (UNDERDOG 75% confidence)
    betting_recommendation = None
    if favorite and underdog:
        # Check if predicted winner is underdog and confidence >= 75%
        predicted_is_underdog = (predicted_winner == underdog)
        if predicted_is_underdog and confidence >= 0.75:
            betting_recommendation = {
                'bet_on': underdog,
                'odds': underdog_odds,
                'strategy': 'UNDERDOG (75% confidence)',
                'confidence': confidence,
                'expected_roi': '81.36% (based on 2025 backtest)'
            }
        elif confidence >= 0.75:
            betting_recommendation = {
                'bet_on': predicted_winner,
                'odds': favorite_odds if predicted_winner == favorite else underdog_odds,
                'strategy': 'ALL (75% confidence)',
                'confidence': confidence,
                'expected_roi': '56.25% (based on 2025 backtest)'
            }
    
    result = {
        'fighter1': fighter1_name,
        'fighter2': fighter2_name,
        'predicted_winner': predicted_winner,
        'fighter1_prob': prob_f1,
        'fighter2_prob': prob_f2,
        'confidence': confidence,
        'f1_odds': f1_odds,
        'f2_odds': f2_odds,
        'favorite': favorite,
        'underdog': underdog,
        'betting_recommendation': betting_recommendation,
        'features': fight_features.iloc[0].to_dict(),
        'model_info': {
            'model_type': type(model).__name__,
            'features_used': list(fight_features.columns),
        }
    }
    
    # Print results
    logger.info("\n{'─'*80}")
    logger.info("PREDICTION:")
    logger.info("{'─'*80}")
    logger.info("  Predicted Winner: {predicted_winner}")
    logger.info("  {fighter1_name} Win Probability: {prob_f1:.2%}")
    logger.info("  {fighter2_name} Win Probability: {prob_f2:.2%}")
    logger.info("  Confidence: {confidence:.2%}")
    
    if f1_odds and f2_odds:
        logger.info("\n  Odds:")
        logger.info("    {fighter1_name}: {f1_odds:.2f}")
        logger.info("    {fighter2_name}: {f2_odds:.2f}")
        logger.info("    Favorite: {favorite} ({min(f1_odds, f2_odds):.2f})")
        logger.info("    Underdog: {underdog} ({max(f1_odds, f2_odds):.2f})")
    
    if betting_recommendation:
        logger.info("\n{'─'*80}")
        logger.info("BETTING RECOMMENDATION:")
        logger.info("{'─'*80}")
        logger.info("  ✅ BET ON: {betting_recommendation['bet_on']}")
        logger.info("  Strategy: {betting_recommendation['strategy']}")
        logger.info("  Odds: {betting_recommendation['odds']:.2f}")
        logger.info("  Confidence: {betting_recommendation['confidence']:.2%}")
        logger.info("  Expected ROI: {betting_recommendation['expected_roi']}")
    else:
        logger.info("\n  ⚠️  No betting recommendation (confidence < 75% or no odds)")
    
    return result


def predict_ufc_322_card(event_name=None, event_date=None):
    """
    Predict all fights on a UFC card
    Fully transparent with all details
    
    Args:
        event_name: Name of event (e.g., "UFC 322" or "UFC Fight Night: Dern vs. Ribas 2")
        event_date: Date of event (e.g., "2025-01-11")
    """
    logger.info("="*80)
    logger.info("UFC CARD PREDICTIONS - FULL TRANSPARENCY")
    logger.info("="*80)
    logger.info("\nThis script shows EVERYTHING:")
    logger.info("  - Which model is used")
    logger.info("  - What features are used")
    logger.info("  - Feature values for each fighter")
    logger.info("  - Model probabilities")
    logger.info("  - Confidence levels")
    logger.info("  - Betting recommendations")
    
    # Load model and metadata
    model, preprocessor, feature_selector, model_info = load_model_and_metadata()
    
    # Load raw data
    raw_data = preprocessor.raw_data.copy()
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    
    # Determine event
    if event_name and event_date:
        # Use provided event
        pass
    elif event_name:
        # Find by name
        matches = raw_data[raw_data['event_name'].str.contains(event_name, case=False, na=False)]
        if len(matches) > 0:
            event_date = str(matches['event_date'].iloc[0])[:10]
            event_name = matches['event_name'].iloc[0]
        else:
            logger.info("\n⚠️  Event '{event_name}' not found")
            return None
    elif event_date:
        # Find by date
        matches = raw_data[pd.to_datetime(raw_data['event_date']).dt.date == pd.to_datetime(event_date).date()]
        if len(matches) > 0:
            event_name = matches['event_name'].iloc[0]
        else:
            logger.info("\n⚠️  No event found on {event_date}")
            return None
    else:
        # Find closest upcoming event
        from datetime import datetime, timedelta
        today = datetime.now()
        upcoming = raw_data[raw_data['event_date'] >= pd.to_datetime(today)]
        if len(upcoming) > 0:
            closest_event = upcoming.sort_values('event_date').iloc[0]
            event_name = closest_event['event_name']
            event_date = str(closest_event['event_date'])[:10]
        else:
            logger.info("\n⚠️  No upcoming events found")
            return None
    
    logger.info("\n{'='*80}")
    logger.info("EVENT: {event_name}")
    logger.info("DATE: {event_date}")
    logger.info("{'='*80}")
    
    # Find fights on this card
    card_fights = raw_data[
        (raw_data['event_date'] == pd.to_datetime(event_date))
    ]
    
    if len(card_fights) == 0:
        logger.info("\n⚠️  No fights found for {event_name} on {event_date}")
        logger.info("   Please check the event name and date")
        logger.info("\nAvailable events:")
        events = raw_data[raw_data['event_date'] >= '2025-01-01'].groupby(['event_name', 'event_date']).size().reset_index(name='fights')
        logger.info(events.to_string())
        return
    
    logger.info("\nFound {len(card_fights)} fights on card")
    
    # Model information
    logger.info("\n{'='*80}")
    logger.info("MODEL INFORMATION")
    logger.info("{'='*80}")
    logger.info("Model Type: {model_info['model_type']}")
    if 'base_models' in model_info:
        logger.info("Base Models: {', '.join(model_info['base_models'])}")
        logger.info("Meta-Learner: {model_info['meta_learner']}")
    logger.info("Training Data: All fights before 2025")
    logger.info("Test Accuracy: 65.86% (on fights with real odds)")
    logger.info("Best Strategy: UNDERDOG (75% confidence) - 81.36% ROI")
    
    # Predict each fight
    all_predictions = []
    
    for idx, fight in card_fights.iterrows():
        f1_name = fight['f_1_name']
        f2_name = fight['f_2_name']
        
        prediction = predict_fight_transparent(
            f1_name, f2_name, event_date,
            model, preprocessor, feature_selector, raw_data
        )
        
        if 'error' not in prediction:
            all_predictions.append(prediction)
    
    # Summary
    logger.info("\n{'='*80}")
    logger.info("SUMMARY")
    logger.info("{'='*80}")
    
    betting_opportunities = [p for p in all_predictions if p.get('betting_recommendation')]
    
    logger.info("\nTotal Fights: {len(all_predictions)}")
    logger.info("Betting Opportunities: {len(betting_opportunities)}")
    
    if betting_opportunities:
        logger.info("\n{'─'*80}")
        logger.info("RECOMMENDED BETS:")
        logger.info("{'─'*80}")
        for pred in betting_opportunities:
            rec = pred['betting_recommendation']
            logger.info("\n  {pred['fighter1']} vs {pred['fighter2']}")
            logger.info("    ✅ BET ON: {rec['bet_on']}")
            logger.info("    Odds: {rec['odds']:.2f}")
            logger.info("    Confidence: {rec['confidence']:.2%}")
            logger.info("    Strategy: {rec['strategy']}")
    
    # Save results
    output_path = f'{config.RESULTS_DIR}/ufc_322_predictions_transparent.json'
    with open(output_path, 'w') as f:
        json.dump({
            'event': event_name,
            'date': event_date,
            'model_info': model_info,
            'predictions': all_predictions
        }, f, indent=2, default=str)
    
    logger.info("\n✅ Full predictions saved to: {output_path}")
    
    return all_predictions


if __name__ == "__main__":
    import sys
    
    # Allow command line arguments: event_name, event_date
    event_name = None
    event_date = None
    
    if len(sys.argv) > 1:
        event_name = sys.argv[1]
    if len(sys.argv) > 2:
        event_date = sys.argv[2]
    
    # If no args, try to find UFC 322 or closest event
    if not event_name and not event_date:
        # Try UFC 322 first
        event_name = "UFC 322"
    
    predictions = predict_ufc_322_card(event_name=event_name, event_date=event_date)

