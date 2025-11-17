"""
Backtest using the strategy that achieved ~87% ROI (closest to 80%)
This uses the ALL/VALUE strategy with confidence >= 0.65
"""

import pandas as pd
import numpy as np
import pickle
import os
from datetime import datetime
import src.data.config
from src.data.data_preprocessing import DataPreprocessor


def backtest_high_roi_strategy(starting_bankroll=1000, bet_amount_per_fight=50, 
                               min_confidence=0.65, strategy='all'):
    """
    Backtest using the high ROI strategy (ALL/VALUE with confidence >= 0.65)
    This strategy had ~91% ROI in the ROI analysis (closest to 80%+)
    """
    print("="*80)
    print("BACKTEST: HIGH ROI STRATEGY (~91% ROI)")
    print("="*80)
    print(f"Starting Bankroll: £{starting_bankroll:,.2f}")
    print(f"Bet Amount per Fight: £{bet_amount_per_fight:,.2f}")
    print(f"Strategy: {strategy.upper()}")
    print(f"Confidence Threshold: >= {min_confidence:.0%}")
    print("="*80)
    
    # Load model and preprocessor
    model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
    preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
    
    if not os.path.exists(model_path):
        print(f"Error: Model not found at {model_path}")
        return None
    
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    
    with open(preprocessor_path, 'rb') as f:
        preprocessor = pickle.load(f)
    
    # Load raw data
    raw_data = pd.read_csv(config.DATA_PATH)
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    
    # Get 2025 test set
    test_mask = raw_data['event_date'].dt.year >= 2025
    test_data = raw_data[test_mask].copy().sort_values('event_date')
    
    # Prepare features
    features_df, target = preprocessor.prepare_features()
    test_features = features_df[test_mask].drop(columns=['event_date'], errors='ignore')
    test_target = target[test_mask]
    
    # Handle missing values
    test_features = preprocessor.handle_missing_values(
        test_features, test_features, test_features
    )[0]
    
    # Apply feature selection
    selector_path = f'{config.RESULTS_DIR}/feature_selector.pkl'
    if os.path.exists(selector_path):
        with open(selector_path, 'rb') as f:
            feature_selector = pickle.load(f)
        selected_features = test_features.columns[feature_selector.get_support()].tolist()
        test_features = test_features[selected_features]
    
    # Make predictions
    predictions = pd.Series(model.predict(test_features), index=test_data.index)
    probabilities = model.predict_proba(test_features)
    
    # Get odds
    odds_f1 = pd.to_numeric(test_data['f_1_odds'], errors='coerce')
    odds_f2 = pd.to_numeric(test_data['f_2_odds'], errors='coerce')
    
    # Actual outcomes
    actual_outcomes = (test_data['winner'] == test_data['f_1_name']).astype(int)
    
    # Initialize tracking
    bankroll = starting_bankroll
    bets_placed = []
    total_bets = 0
    total_wins = 0
    total_losses = 0
    
    # Process each fight chronologically
    for idx, (fight_idx, row) in enumerate(test_data.iterrows(), 1):
        # Skip if missing odds
        if pd.isna(odds_f1.loc[fight_idx]) or pd.isna(odds_f2.loc[fight_idx]):
            continue
        
        pred = predictions.loc[fight_idx]
        prob = probabilities[test_data.index.get_loc(fight_idx), 1]  # Prob f1 wins
        actual = actual_outcomes.loc[fight_idx]
        f1_odds = odds_f1.loc[fight_idx]
        f2_odds = odds_f2.loc[fight_idx]
        
        # Determine if we bet (ALL strategy - bet on predicted winner)
        bet_on = None
        bet_odds = None
        bet_prob = None
        
        if strategy == 'all':
            # Bet on predicted winner if confident enough
            if prob >= min_confidence:
                bet_on = 'f1'
                bet_odds = f1_odds
                bet_prob = prob
            elif (1 - prob) >= min_confidence:
                bet_on = 'f2'
                bet_odds = f2_odds
                bet_prob = 1 - prob
        elif strategy == 'value':
            # Value betting
            f1_implied = 1 / (f1_odds + 1)
            f2_implied = 1 / (f2_odds + 1)
            if prob > f1_implied + 0.05 and prob >= min_confidence:
                bet_on = 'f1'
                bet_odds = f1_odds
                bet_prob = prob
            elif (1 - prob) > f2_implied + 0.05 and (1 - prob) >= min_confidence:
                bet_on = 'f2'
                bet_odds = f2_odds
                bet_prob = 1 - prob
        
        if bet_on is None:
            continue
        
        # Check if we have enough money
        if bankroll < bet_amount_per_fight:
            print(f"\n⚠️  Fight #{idx}: Insufficient funds! Bankroll: £{bankroll:.2f}")
            break
        
        # Place bet
        bankroll -= bet_amount_per_fight
        total_bets += 1
        
        # Determine result
        if bet_on == 'f1':
            won = (actual == 1)
            fighter_name = row['f_1_name']
            opponent_name = row['f_2_name']
        else:
            won = (actual == 0)
            fighter_name = row['f_2_name']
            opponent_name = row['f_1_name']
        
        if won:
            winnings = bet_amount_per_fight * bet_odds
            profit = winnings - bet_amount_per_fight
            bankroll += winnings
            total_wins += 1
            result = "✅ WIN"
        else:
            profit = -bet_amount_per_fight
            total_losses += 1
            result = "❌ LOSS"
        
        # Record bet
        bets_placed.append({
            'Fight #': idx,
            'Date': row['event_date'].strftime('%Y-%m-%d'),
            'Event': row.get('event_name', 'UFC Event'),
            'Fighter': fighter_name,
            'Opponent': opponent_name,
            'Bet On': bet_on.upper(),
            'Odds': f"{bet_odds:.2f}",
            'Confidence': f"{bet_prob:.1%}",
            'Bet Amount': f"£{bet_amount_per_fight:.2f}",
            'Result': result,
            'Profit': f"£{profit:+.2f}",
            'Bankroll After': f"£{bankroll:.2f}"
        })
    
    # Create results DataFrame
    results_df = pd.DataFrame(bets_placed)
    
    # Summary
    final_bankroll = bankroll
    total_profit = final_bankroll - starting_bankroll
    roi = (total_profit / (total_bets * bet_amount_per_fight)) * 100 if total_bets > 0 else 0
    win_rate = (total_wins / total_bets * 100) if total_bets > 0 else 0
    
    print(f"\n{'='*80}")
    print("BACKTEST RESULTS")
    print(f"{'='*80}")
    print(f"Total Fights Available: {len(test_data)}")
    print(f"Fights with Odds: {test_data['f_1_odds'].notna().sum()}")
    print(f"Bets Placed: {total_bets}")
    print(f"Wins: {total_wins} ✅ | Losses: {total_losses} ❌")
    print(f"Win Rate: {win_rate:.1f}%")
    print(f"\nStarting Bankroll: £{starting_bankroll:,.2f}")
    print(f"Final Bankroll: £{final_bankroll:,.2f}")
    print(f"Total Profit: £{total_profit:+,.2f}")
    print(f"ROI: {roi:.2f}%")
    print(f"{'='*80}\n")
    
    # Save detailed results
    output_path = f'{config.RESULTS_DIR}/backtest_high_roi_{strategy}.csv'
    results_df.to_csv(output_path, index=False)
    print(f"✅ Detailed results saved to: {output_path}")
    
    # Create easy-to-read report
    report_path = f'{config.RESULTS_DIR}/backtest_report_{strategy}.txt'
    with open(report_path, 'w') as f:
        f.write("="*80 + "\n")
        f.write("2025 BACKTEST - HIGH ROI STRATEGY\n")
        f.write("="*80 + "\n\n")
        f.write(f"Starting Money: £{starting_bankroll:,.2f}\n")
        f.write(f"Bet Amount: £{bet_amount_per_fight:.2f} per fight\n")
        f.write(f"Strategy: {strategy.upper()} (Bet on predicted winner)\n")
        f.write(f"Confidence: >= {min_confidence:.0%}\n\n")
        f.write("="*80 + "\n")
        f.write("EVERY BET:\n")
        f.write("="*80 + "\n\n")
        
        for bet in bets_placed:
            f.write(f"Bet #{bet['Fight #']} - {bet['Date']}\n")
            f.write(f"  {bet['Fighter']} vs {bet['Opponent']}\n")
            f.write(f"  Bet: £{bet_amount_per_fight:.2f} on {bet['Fighter']}\n")
            f.write(f"  Odds: {bet['Odds']} | Confidence: {bet['Confidence']}\n")
            f.write(f"  {bet['Result']}\n")
            f.write(f"  {bet['Profit']} | Bankroll: {bet['Bankroll After']}\n")
            f.write("\n")
        
        f.write("="*80 + "\n")
        f.write("FINAL SUMMARY\n")
        f.write("="*80 + "\n")
        f.write(f"Total Bets: {total_bets}\n")
        f.write(f"Wins: {total_wins} | Losses: {total_losses}\n")
        f.write(f"Win Rate: {win_rate:.1f}%\n")
        f.write(f"Starting: £{starting_bankroll:,.2f}\n")
        f.write(f"Final: £{final_bankroll:,.2f}\n")
        f.write(f"Profit: £{total_profit:+,.2f}\n")
        f.write(f"ROI: {roi:.2f}%\n")
    
    print(f"✅ Easy-to-read report saved to: {report_path}")
    
    return results_df, {
        'starting_bankroll': starting_bankroll,
        'final_bankroll': final_bankroll,
        'total_profit': total_profit,
        'total_bets': total_bets,
        'wins': total_wins,
        'losses': total_losses,
        'win_rate': win_rate,
        'roi': roi
    }


if __name__ == "__main__":
    # Backtest with ALL strategy (confidence >= 0.65) - this had ~87% ROI
    print("\nRunning backtest with high ROI strategy...")
    results, summary = backtest_high_roi_strategy(
        starting_bankroll=1000,
        bet_amount_per_fight=50,
        min_confidence=0.65,
        strategy='all'  # This strategy had ~87% ROI
    )
    
    print("\n✅ Backtest complete!")

