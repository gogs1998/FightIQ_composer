"""
Extract top 50 features and create final betting report
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import pickle
import os
import config
import numpy as np


def extract_top_50_features():
    """Extract top 50 features from base models in stacking ensemble"""
    logger.info("="*80)
    logger.info("TOP 50 FEATURES")
    logger.info("="*80)
    
    # Load stacking model
    model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
    if not os.path.exists(model_path):
        logger.info("Model not found!")
        return None
    
    with open(model_path, 'rb') as f:
        stacking_model = pickle.load(f)
    
    # Get base models from stacking
    base_models = stacking_model.estimators_
    
    # Load preprocessor
    preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
    with open(preprocessor_path, 'rb') as f:
        preprocessor = pickle.load(f)
    
    # Get feature names
    raw_data = pd.read_csv(config.DATA_PATH)
    features_df, _ = preprocessor.prepare_features()
    
    # Apply feature selection
    selector_path = f'{config.RESULTS_DIR}/feature_selector.pkl'
    if os.path.exists(selector_path):
        with open(selector_path, 'rb') as f:
            feature_selector = pickle.load(f)
        all_features = [col for col in features_df.columns if col != 'event_date']
        selected_features = [all_features[i] for i in range(len(all_features)) 
                           if i < len(feature_selector.get_support()) and feature_selector.get_support()[i]]
    else:
        selected_features = [col for col in features_df.columns if col != 'event_date']
    
    # Get feature importance from XGBoost (first base model)
    xgb_model = None
    if hasattr(stacking_model, 'estimators_') and len(stacking_model.estimators_) > 0:
        # Try to find XGBoost model
        for estimator in stacking_model.estimators_:
            if isinstance(estimator, tuple):
                name, model = estimator
                if 'xgb' in name.lower() or hasattr(model, 'feature_importances_'):
                    xgb_model = model
                    break
            elif hasattr(estimator, 'feature_importances_'):
                xgb_model = estimator
                break
        
        # If still not found, try first estimator
        if xgb_model is None:
            first_est = stacking_model.estimators_[0]
            if isinstance(first_est, tuple):
                xgb_model = first_est[1]
            else:
                xgb_model = first_est
        
        if hasattr(xgb_model, 'feature_importances_'):
            feature_names = selected_features[:len(xgb_model.feature_importances_)]
            
            importance_df = pd.DataFrame({
                'feature': feature_names,
                'importance': xgb_model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            top_50 = importance_df.head(50)
            
            logger.info("\nTop 50 Features:")
            logger.info("="*80)
            logger.info("{'Rank':<6} {'Feature':<50} {'Importance':<15}")
            logger.info("-"*80)
            
            for idx, (_, row) in enumerate(top_50.iterrows(), 1):
                logger.info("{idx:<6} {row['feature']:<50} {row['importance']:<15.6f}")
            
            # Save
            output_path = f'{config.RESULTS_DIR}/top_50_features.csv'
            top_50.to_csv(output_path, index=False)
            logger.info("\n✅ Saved to: {output_path}")
            
            return top_50
    
    return None


def create_final_betting_report():
    """Create final betting report using ROI analysis results"""
    logger.info("\n" + "="*80)
    logger.info("CREATING FINAL BETTING REPORT")
    logger.info("="*80)
    
    # Load best strategy bets
    bets_path = f'{config.RESULTS_DIR}/best_strategy_bets.csv'
    if not os.path.exists(bets_path):
        logger.info("Best strategy bets not found!")
        return
    
    bets_df = pd.read_csv(bets_path)
    
    # Load raw data for fight details
    raw_data = pd.read_csv(config.DATA_PATH)
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    
    # Get 2025 fights with odds
    test_mask = raw_data['event_date'].dt.year >= 2025
    test_data = raw_data[test_mask].copy()
    has_odds = test_data['f_1_odds'].notna() & test_data['f_2_odds'].notna()
    test_data = test_data[has_odds].sort_values('event_date').reset_index(drop=True)
    
    # Load model for predictions
    model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
    preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
    
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    
    with open(preprocessor_path, 'rb') as f:
        preprocessor = pickle.load(f)
    
    # Prepare features
    features_df, _ = preprocessor.prepare_features()
    test_features = features_df[test_mask][has_odds].drop(columns=['event_date'], errors='ignore')
    test_features = preprocessor.handle_missing_values(test_features, test_features, test_features)[0]
    
    selector_path = f'{config.RESULTS_DIR}/feature_selector.pkl'
    if os.path.exists(selector_path):
        with open(selector_path, 'rb') as f:
            feature_selector = pickle.load(f)
        selected_features = test_features.columns[feature_selector.get_support()].tolist()
        test_features = test_features[selected_features]
    
    probabilities = model.predict_proba(test_features)
    
    # Match bets to fights
    starting_bankroll = 1000
    bet_amount = 50
    bankroll = starting_bankroll
    
    report_lines = []
    report_lines.append("="*80)
    report_lines.append("2025 BETTING REPORT - FOR YOUR BROTHER")
    report_lines.append("="*80)
    report_lines.append("")
    report_lines.append(f"Starting Money: £{starting_bankroll:,.2f}")
    report_lines.append(f"Bet Amount: £{bet_amount:.2f} per fight")
    report_lines.append(f"Strategy: Bet on UNDERDOGS only (when model is 65%+ confident)")
    report_lines.append("")
    report_lines.append("="*80)
    report_lines.append("EVERY BET WE PLACED:")
    report_lines.append("="*80)
    report_lines.append("")
    
    bet_count = 0
    total_wins = 0
    total_losses = 0
    
    for idx, (fight_idx, fight_row) in enumerate(test_data.iterrows(), 1):
        f1_odds = pd.to_numeric(fight_row['f_1_odds'], errors='coerce')
        f2_odds = pd.to_numeric(fight_row['f_2_odds'], errors='coerce')
        
        if pd.isna(f1_odds) or pd.isna(f2_odds):
            continue
        
        prob_f1 = probabilities[idx-1, 1]
        prob_f2 = 1 - prob_f1
        
        # Underdog strategy with confidence >= 0.65
        bet_on = None
        bet_odds = None
        bet_prob = None
        
        if f1_odds > f2_odds and prob_f1 >= 0.65:
            bet_on = 'f1'
            bet_odds = f1_odds
            bet_prob = prob_f1
        elif f2_odds > f1_odds and prob_f2 >= 0.65:
            bet_on = 'f2'
            bet_odds = f2_odds
            bet_prob = prob_f2
        
        if bet_on is None:
            continue
        
        bankroll -= bet_amount
        bet_count += 1
        
        # Result
        actual_winner = fight_row['winner']
        f1_name = fight_row['f_1_name']
        f2_name = fight_row['f_2_name']
        
        if bet_on == 'f1':
            fighter_bet = f1_name
            won = (actual_winner == f1_name)
        else:
            fighter_bet = f2_name
            won = (actual_winner == f2_name)
        
        if won:
            winnings = bet_amount * bet_odds
            profit = winnings - bet_amount
            bankroll += winnings
            total_wins += 1
            result = "✅ WIN"
        else:
            profit = -bet_amount
            total_losses += 1
            result = "❌ LOSS"
        
        # Format entry
        report_lines.append(f"Bet #{bet_count} - {fight_row['event_date'].strftime('%B %d, %Y')}")
        report_lines.append(f"  {f1_name} vs {f2_name}")
        report_lines.append(f"  💷 Bet £{bet_amount:.2f} on {fighter_bet}")
        report_lines.append(f"  📊 Odds: {bet_odds:.2f} | Model Confidence: {bet_prob:.0%}")
        report_lines.append(f"  {result}")
        report_lines.append(f"  💰 Profit: £{profit:+.2f} | Bankroll: £{bankroll:.2f}")
        report_lines.append("")
    
    # Summary
    final_bankroll = bankroll
    total_profit = final_bankroll - starting_bankroll
    roi = (total_profit / (bet_count * bet_amount)) * 100 if bet_count > 0 else 0
    
    report_lines.append("="*80)
    report_lines.append("FINAL RESULTS")
    report_lines.append("="*80)
    report_lines.append(f"Total Bets: {bet_count}")
    report_lines.append(f"Wins: {total_wins} ✅ | Losses: {total_losses} ❌")
    report_lines.append(f"Win Rate: {(total_wins/bet_count*100):.1f}%")
    report_lines.append("")
    report_lines.append(f"💰 Starting: £{starting_bankroll:,.2f}")
    report_lines.append(f"💰 Final: £{final_bankroll:,.2f}")
    report_lines.append(f"💰 Profit: £{total_profit:+,.2f}")
    report_lines.append(f"💰 ROI: {roi:.2f}%")
    report_lines.append("="*80)
    
    # Save
    report_path = f'{config.RESULTS_DIR}/betting_report_final.txt'
    with open(report_path, 'w') as f:
        f.write('\n'.join(report_lines))
    
    logger.info("\n✅ Final report saved to: {report_path}")
    logger.info("\n📊 Summary:")
    logger.info("   Bets: {bet_count}")
    logger.info("   Wins: {total_wins} | Losses: {total_losses}")
    logger.info("   Win Rate: {(total_wins/bet_count*100):.1f}%")
    logger.info("   Starting: £{starting_bankroll:,.2f}")
    logger.info("   Final: £{final_bankroll:,.2f}")
    logger.info("   Profit: £{total_profit:+,.2f}")
    logger.info("   ROI: {roi:.2f}%")
    
    return bet_count, total_wins, total_losses, final_bankroll, total_profit


if __name__ == "__main__":
    # Extract features
    top_features = extract_top_50_features()
    
    # Create betting report
    create_final_betting_report()
    
    logger.info("\n✅ All done! Check the results_improved/ folder for:")
    logger.info("   - top_50_features.csv (Top 50 features)")
    logger.info("   - betting_report_final.txt (Complete betting report)")

