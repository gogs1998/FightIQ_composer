"""
Create complete betting report with fight names and dates
Easy to read format for showing to others
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import os
import config


def create_complete_report():
    """Create complete betting report with all fight details"""
    logger.info("="*80)
    logger.info("CREATING COMPLETE BETTING REPORT")
    logger.info("="*80)
    
    # Load best strategy bets
    bets_path = f'{config.RESULTS_DIR}/best_strategy_bets.csv'
    if not os.path.exists(bets_path):
        logger.info("Best strategy bets file not found.")
        return
    
    bets_df = pd.read_csv(bets_path)
    
    # Load raw data
    raw_data = pd.read_csv(config.DATA_PATH)
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    
    # Get 2025 fights with odds, sorted by date
    test_mask = raw_data['event_date'].dt.year >= 2025
    test_data = raw_data[test_mask].copy()
    has_odds = test_data['f_1_odds'].notna() & test_data['f_2_odds'].notna()
    test_data = test_data[has_odds].sort_values('event_date').reset_index(drop=True)
    
    # Load model to get predictions
    import pickle
    model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
    preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
    
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    
    with open(preprocessor_path, 'rb') as f:
        preprocessor = pickle.load(f)
    
    # Prepare features
    features_df, target = preprocessor.prepare_features()
    test_features = features_df[test_mask][has_odds].drop(columns=['event_date'], errors='ignore')
    
    # Handle missing values and feature selection
    test_features = preprocessor.handle_missing_values(
        test_features, test_features, test_features
    )[0]
    
    selector_path = f'{config.RESULTS_DIR}/feature_selector.pkl'
    if os.path.exists(selector_path):
        with open(selector_path, 'rb') as f:
            feature_selector = pickle.load(f)
        selected_features = test_features.columns[feature_selector.get_support()].tolist()
        test_features = test_features[selected_features]
    
    # Get predictions
    probabilities = model.predict_proba(test_features)
    
    # Match bets to fights
    starting_bankroll = 1000
    bet_amount = 50
    bankroll = starting_bankroll
    
    report_lines = []
    report_lines.append("="*80)
    report_lines.append("2025 BETTING REPORT - COMPLETE")
    report_lines.append("="*80)
    report_lines.append("")
    report_lines.append(f"Starting Bankroll: £{starting_bankroll:,.2f}")
    report_lines.append(f"Bet Amount: £{bet_amount:.2f} per fight")
    report_lines.append(f"Strategy: UNDERDOG (Bet on underdogs only)")
    report_lines.append(f"Confidence Threshold: >= 65%")
    report_lines.append("")
    report_lines.append("="*80)
    report_lines.append("EVERY BET PLACED IN 2025:")
    report_lines.append("="*80)
    report_lines.append("")
    
    bet_count = 0
    total_wins = 0
    total_losses = 0
    
    # Process fights chronologically
    for idx, (fight_idx, fight_row) in enumerate(test_data.iterrows(), 1):
        f1_odds = pd.to_numeric(fight_row['f_1_odds'], errors='coerce')
        f2_odds = pd.to_numeric(fight_row['f_2_odds'], errors='coerce')
        
        if pd.isna(f1_odds) or pd.isna(f2_odds):
            continue
        
        prob_f1_wins = probabilities[idx-1, 1]
        prob_f2_wins = 1 - prob_f1_wins
        
        # Check if we bet (underdog strategy, confidence >= 0.65)
        bet_on = None
        bet_odds = None
        bet_prob = None
        
        if f1_odds > f2_odds and prob_f1_wins >= 0.65:  # f1 is underdog
            bet_on = 'f1'
            bet_odds = f1_odds
            bet_prob = prob_f1_wins
        elif f2_odds > f1_odds and prob_f2_wins >= 0.65:  # f2 is underdog
            bet_on = 'f2'
            bet_odds = f2_odds
            bet_prob = prob_f2_wins
        
        if bet_on is None:
            continue
        
        # Place bet
        bankroll -= bet_amount
        bet_count += 1
        
        # Check result
        actual_winner = fight_row['winner']
        f1_name = fight_row['f_1_name']
        f2_name = fight_row['f_2_name']
        
        if bet_on == 'f1':
            fighter_bet_on = f1_name
            opponent = f2_name
            won = (actual_winner == f1_name)
        else:
            fighter_bet_on = f2_name
            opponent = f1_name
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
        
        # Add to report
        report_lines.append(f"Bet #{bet_count} - {fight_row['event_date'].strftime('%B %d, %Y')}")
        report_lines.append(f"  Fight: {f1_name} vs {f2_name}")
        report_lines.append(f"  Bet: £{bet_amount:.2f} on {fighter_bet_on}")
        report_lines.append(f"  Odds: {bet_odds:.2f} | Confidence: {bet_prob:.1%}")
        report_lines.append(f"  Result: {result}")
        report_lines.append(f"  Profit: £{profit:+.2f}")
        report_lines.append(f"  Bankroll: £{bankroll:.2f}")
        report_lines.append("")
    
    # Final summary
    final_bankroll = bankroll
    total_profit = final_bankroll - starting_bankroll
    roi = (total_profit / (bet_count * bet_amount)) * 100 if bet_count > 0 else 0
    
    report_lines.append("="*80)
    report_lines.append("FINAL SUMMARY")
    report_lines.append("="*80)
    report_lines.append(f"Total Bets Placed: {bet_count}")
    report_lines.append(f"Wins: {total_wins} | Losses: {total_losses}")
    report_lines.append(f"Win Rate: {(total_wins/bet_count*100):.1f}%")
    report_lines.append("")
    report_lines.append(f"Starting Bankroll: £{starting_bankroll:,.2f}")
    report_lines.append(f"Final Bankroll: £{final_bankroll:,.2f}")
    report_lines.append(f"Total Profit: £{total_profit:+,.2f}")
    report_lines.append(f"ROI: {roi:.2f}%")
    report_lines.append("="*80)
    
    # Save
    report_path = f'{config.RESULTS_DIR}/betting_report_2025_complete.txt'
    with open(report_path, 'w') as f:
        f.write('\n'.join(report_lines))
    
    logger.info("\n✅ Complete report saved to: {report_path}")
    logger.info("\nSummary:")
    logger.info("  Bets: {bet_count}")
    logger.info("  Wins: {total_wins} | Losses: {total_losses}")
    logger.info("  Win Rate: {(total_wins/bet_count*100):.1f}%")
    logger.info("  Starting: £{starting_bankroll:,.2f}")
    logger.info("  Final: £{final_bankroll:,.2f}")
    logger.info("  Profit: £{total_profit:+,.2f}")
    logger.info("  ROI: {roi:.2f}%")


if __name__ == "__main__":
    create_complete_report()

