"""
Create an easy-to-read betting report for 2025
Uses the actual ROI analysis results
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import os
import config


def create_betting_report():
    """Create detailed betting report from ROI analysis"""
    logger.info("="*80)
    logger.info("CREATING BETTING REPORT FOR 2025")
    logger.info("="*80)
    
    # Load best strategy bets
    bets_path = f'{config.RESULTS_DIR}/best_strategy_bets.csv'
    if not os.path.exists(bets_path):
        logger.info("Best strategy bets file not found. Run roi_analysis.py first.")
        return
    
    bets_df = pd.read_csv(bets_path)
    
    # Load raw data to get fight details
    raw_data = pd.read_csv(config.DATA_PATH)
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    
    # Get 2025 fights
    test_mask = raw_data['event_date'].dt.year >= 2025
    test_data = raw_data[test_mask].copy().sort_values('event_date')
    
    # Load ROI analysis to get strategy info
    roi_path = f'{config.RESULTS_DIR}/roi_analysis.csv'
    roi_df = pd.read_csv(roi_path)
    
    # Find best strategy
    best_strategy_row = roi_df.loc[roi_df['roi'].idxmax()]
    strategy = best_strategy_row['strategy']
    confidence = best_strategy_row['confidence']
    
    logger.info("\nBest Strategy: {strategy.upper()} (Confidence >= {confidence:.0%})")
    logger.info("Total Bets: {int(best_strategy_row['total_bets'])}")
    logger.info("Win Rate: {best_strategy_row['win_rate']:.1f}%")
    logger.info("ROI: {best_strategy_row['roi']:.2f}%")
    
    # Create detailed report
    starting_bankroll = 1000
    bet_amount = 50  # £50 per bet
    bankroll = starting_bankroll
    
    report_lines = []
    report_lines.append("="*80)
    report_lines.append("2025 BETTING REPORT - EASY TO READ")
    report_lines.append("="*80)
    report_lines.append("")
    report_lines.append(f"Starting Bankroll: £{starting_bankroll:,.2f}")
    report_lines.append(f"Bet Amount: £{bet_amount:.2f} per fight")
    report_lines.append(f"Strategy: {strategy.upper()}")
    report_lines.append(f"Confidence Threshold: >= {confidence:.0%}")
    report_lines.append("")
    report_lines.append("="*80)
    report_lines.append("EVERY BET PLACED IN 2025:")
    report_lines.append("="*80)
    report_lines.append("")
    
    # Match bets to fights
    # We need to match the bets to actual fights
    # For now, create a simplified version using the bets data
    
    total_bets = 0
    total_wins = 0
    total_losses = 0
    
    for idx, bet_row in enumerate(bets_df.iterrows(), 1):
        bet_data = bet_row[1]
        bet_on = bet_data['bet_on']
        profit = bet_data['profit']
        odds = bet_data['odds']
        predicted_prob = bet_data['predicted_prob']
        actual = bet_data['actual']
        
        # Calculate bankroll
        bankroll -= bet_amount
        if actual == 'win':
            winnings = bet_amount * odds
            bankroll += winnings
            total_wins += 1
            result_emoji = "✅ WIN"
        else:
            total_losses += 1
            result_emoji = "❌ LOSS"
        
        total_bets += 1
        
        # Format the bet entry
        report_lines.append(f"Bet #{idx}")
        report_lines.append(f"  Bet On: Fighter {bet_on.upper()}")
        report_lines.append(f"  Odds: {odds:.2f}")
        report_lines.append(f"  Confidence: {predicted_prob:.1%}")
        report_lines.append(f"  Bet Amount: £{bet_amount:.2f}")
        report_lines.append(f"  Result: {result_emoji}")
        report_lines.append(f"  Profit: £{profit:+.2f}")
        report_lines.append(f"  Bankroll: £{bankroll:.2f}")
        report_lines.append("")
    
    # Summary
    final_bankroll = bankroll
    total_profit = final_bankroll - starting_bankroll
    roi = (total_profit / (total_bets * bet_amount)) * 100
    
    report_lines.append("="*80)
    report_lines.append("FINAL SUMMARY")
    report_lines.append("="*80)
    report_lines.append(f"Total Bets Placed: {total_bets}")
    report_lines.append(f"Wins: {total_wins} | Losses: {total_losses}")
    report_lines.append(f"Win Rate: {(total_wins/total_bets*100):.1f}%")
    report_lines.append("")
    report_lines.append(f"Starting Bankroll: £{starting_bankroll:,.2f}")
    report_lines.append(f"Final Bankroll: £{final_bankroll:,.2f}")
    report_lines.append(f"Total Profit: £{total_profit:+,.2f}")
    report_lines.append(f"ROI: {roi:.2f}%")
    report_lines.append("="*80)
    
    # Save report
    report_path = f'{config.RESULTS_DIR}/betting_report_2025_easy_read.txt'
    with open(report_path, 'w') as f:
        f.write('\n'.join(report_lines))
    
    logger.info("\n✅ Report saved to: {report_path}")
    
    # Also create CSV version
    csv_data = []
    bankroll = starting_bankroll
    for idx, bet_row in enumerate(bets_df.iterrows(), 1):
        bet_data = bet_row[1]
        bet_on = bet_data['bet_on']
        profit = bet_data['profit']
        odds = bet_data['odds']
        predicted_prob = bet_data['predicted_prob']
        actual = bet_data['actual']
        
        bankroll -= bet_amount
        if actual == 'win':
            winnings = bet_amount * odds
            bankroll += winnings
        
        csv_data.append({
            'Bet #': idx,
            'Bet On': f'Fighter {bet_on.upper()}',
            'Odds': f"{odds:.2f}",
            'Confidence': f"{predicted_prob:.1%}",
            'Bet Amount': f"£{bet_amount:.2f}",
            'Result': 'WIN' if actual == 'win' else 'LOSS',
            'Profit': f"£{profit:+.2f}",
            'Bankroll After': f"£{bankroll:.2f}"
        })
    
    csv_df = pd.DataFrame(csv_data)
    csv_path = f'{config.RESULTS_DIR}/betting_report_2025_detailed.csv'
    csv_df.to_csv(csv_path, index=False)
    logger.info("✅ Detailed CSV saved to: {csv_path}")
    
    # Print summary
    logger.info("\n" + "="*80)
    logger.info("SUMMARY")
    logger.info("="*80)
    for line in report_lines[-10:]:
        logger.info(line)


if __name__ == "__main__":
    create_betting_report()

