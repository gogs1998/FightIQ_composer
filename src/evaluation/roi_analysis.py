"""
ROI Analysis for 2025 Test Set
Calculates betting returns based on model predictions and actual odds
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import pickle
import os
from src.data.data_preprocessing import DataPreprocessor
import src.data.config


def calculate_roi(predictions, probabilities, actual_outcomes, odds_f1, odds_f2, 
                 bet_amount=100, min_confidence=0.0, strategy='all'):
    """
    Calculate ROI for different betting strategies
    
    Args:
        predictions: Model predictions (1 = f1 wins, 0 = f2 wins)
        probabilities: Model probabilities [prob_f2_wins, prob_f1_wins]
        actual_outcomes: Actual outcomes (1 = f1 wins, 0 = f2 wins)
        odds_f1: Odds for fighter 1
        odds_f2: Odds for fighter 2
        bet_amount: Amount to bet per fight
        min_confidence: Minimum confidence threshold to bet
        strategy: 'all', 'favorite', 'underdog', 'value'
    
    Returns:
        Dictionary with ROI metrics
    """
    results = []
    
    for i in range(len(predictions)):
        # Skip if missing odds
        if pd.isna(odds_f1.iloc[i]) or pd.isna(odds_f2.iloc[i]):
            continue
        
        pred = predictions.iloc[i]
        prob = probabilities[i, 1]  # Probability f1 wins
        actual = actual_outcomes.iloc[i]
        f1_odds = odds_f1.iloc[i]
        f2_odds = odds_f2.iloc[i]
        
        # Calculate implied probabilities
        f1_implied_prob = 1 / (f1_odds + 1)
        f2_implied_prob = 1 / (f2_odds + 1)
        
        # Determine if we bet and on whom
        bet_f1 = False
        bet_f2 = False
        
        if strategy == 'all':
            # Bet on predicted winner if confidence >= threshold
            if prob >= min_confidence:
                bet_f1 = True
            elif (1 - prob) >= min_confidence:
                bet_f2 = True
        elif strategy == 'favorite':
            # Bet on favorite (lower odds)
            if f1_odds < f2_odds and prob >= min_confidence:
                bet_f1 = True
            elif f2_odds < f1_odds and (1 - prob) >= min_confidence:
                bet_f2 = True
        elif strategy == 'underdog':
            # Bet on underdog (higher odds)
            if f1_odds > f2_odds and prob >= min_confidence:
                bet_f1 = True
            elif f2_odds > f1_odds and (1 - prob) >= min_confidence:
                bet_f2 = True
        elif strategy == 'value':
            # Bet when model probability > implied probability (value betting)
            if prob > f1_implied_prob + 0.05 and prob >= min_confidence:  # 5% edge
                bet_f1 = True
            elif (1 - prob) > f2_implied_prob + 0.05 and (1 - prob) >= min_confidence:
                bet_f2 = True
        
        # Calculate result
        if bet_f1:
            if actual == 1:  # f1 wins
                profit = bet_amount * f1_odds
            else:  # f1 loses
                profit = -bet_amount
            results.append({
                'bet_on': 'f1',
                'bet_amount': bet_amount,
                'profit': profit,
                'odds': f1_odds,
                'predicted_prob': prob,
                'implied_prob': f1_implied_prob,
                'actual': 'win' if actual == 1 else 'loss'
            })
        elif bet_f2:
            if actual == 0:  # f2 wins
                profit = bet_amount * f2_odds
            else:  # f2 loses
                profit = -bet_amount
            results.append({
                'bet_on': 'f2',
                'bet_amount': bet_amount,
                'profit': profit,
                'odds': f2_odds,
                'predicted_prob': 1 - prob,
                'implied_prob': f2_implied_prob,
                'actual': 'win' if actual == 0 else 'loss'
            })
    
    if len(results) == 0:
        return {
            'total_bets': 0,
            'total_profit': 0,
            'roi': 0,
            'win_rate': 0,
            'avg_odds': 0
        }
    
    results_df = pd.DataFrame(results)
    total_bets = len(results_df)
    total_profit = results_df['profit'].sum()
    total_wagered = results_df['bet_amount'].sum()
    roi = (total_profit / total_wagered) * 100 if total_wagered > 0 else 0
    win_rate = (results_df['actual'] == 'win').sum() / total_bets * 100
    avg_odds = results_df['odds'].mean()
    
    return {
        'total_bets': total_bets,
        'total_profit': total_profit,
        'total_wagered': total_wagered,
        'roi': roi,
        'win_rate': win_rate,
        'avg_odds': avg_odds,
        'wins': (results_df['actual'] == 'win').sum(),
        'losses': (results_df['actual'] == 'loss').sum(),
        'results': results_df
    }


def analyze_roi():
    """Main ROI analysis function"""
    logger.info("="*80)
    logger.info("ROI ANALYSIS FOR 2025 TEST SET")
    logger.info("="*80)
    
    # Load model and preprocessor
    logger.info("\nLoading model and preprocessor...")
    model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
    preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
    
    if not os.path.exists(model_path):
        logger.info("Error: Model not found at {model_path}")
        logger.info("Please run main_pipeline.py first to train the model.")
        return
    
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    
    with open(preprocessor_path, 'rb') as f:
        preprocessor = pickle.load(f)
    
    # Load raw data
    logger.info("Loading data...")
    raw_data = pd.read_csv(config.DATA_PATH)
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    
    # Get 2025 test set
    test_mask = raw_data['event_date'].dt.year >= 2025
    test_data = raw_data[test_mask].copy()
    
    logger.info("\n2025 Test Set: {len(test_data)} fights")
    logger.info("Fights with odds: {test_data['f_1_odds'].notna().sum()} ({test_data['f_1_odds'].notna().sum()/len(test_data)*100:.1f}%)")
    logger.info("Fights without odds: {test_data['f_1_odds'].isna().sum()} ({test_data['f_1_odds'].isna().sum()/len(test_data)*100:.1f}%)")
    
    # Prepare features for test set
    logger.info("\nPreparing features...")
    features_df, target = preprocessor.prepare_features()
    test_features = features_df[test_mask].drop(columns=['event_date'], errors='ignore')
    test_target = target[test_mask]
    
    # Handle missing values
    test_features = preprocessor.handle_missing_values(
        test_features, test_features, test_features
    )[0]  # Just get first element
    
    # Apply feature selection if used (must match training)
    selector_path = f'{config.RESULTS_DIR}/feature_selector.pkl'
    if os.path.exists(selector_path):
        logger.info("Applying feature selection...")
        with open(selector_path, 'rb') as f:
            feature_selector = pickle.load(f)
        # Get selected feature names
        selected_features = test_features.columns[feature_selector.get_support()].tolist()
        test_features = test_features[selected_features]
        logger.info("Selected {len(selected_features)} features")
    
    # Make predictions
    logger.info("Making predictions...")
    predictions = pd.Series(model.predict(test_features), index=test_data.index)
    probabilities = model.predict_proba(test_features)
    
    # Get odds
    odds_f1 = pd.to_numeric(test_data['f_1_odds'], errors='coerce')
    odds_f2 = pd.to_numeric(test_data['f_2_odds'], errors='coerce')
    
    # Create actual outcomes (1 = f1 wins, 0 = f2 wins)
    actual_outcomes = (test_data['winner'] == test_data['f_1_name']).astype(int)
    
    # Calculate ROI for different strategies
    logger.info("\n" + "="*80)
    logger.info("ROI ANALYSIS BY STRATEGY")
    logger.info("="*80)
    
    strategies = ['all', 'favorite', 'underdog', 'value']
    confidence_levels = [0.0, 0.55, 0.60, 0.65, 0.70]
    
    all_results = []
    
    for strategy in strategies:
        logger.info("\n{strategy.upper()} Strategy:")
        logger.info("-"*80)
        for conf in confidence_levels:
            roi_result = calculate_roi(
                predictions, probabilities, actual_outcomes,
                odds_f1, odds_f2,
                bet_amount=100,
                min_confidence=conf,
                strategy=strategy
            )
            
            if roi_result['total_bets'] > 0:
                logger.info(f"  Confidence >= {conf:.2f}: "
                      f"{roi_result['total_bets']} bets, "
                      f"ROI: {roi_result['roi']:.2f}%, "
                      f"Win Rate: {roi_result['win_rate']:.1f}%, "
                      f"Profit: ${roi_result['total_profit']:.2f}")
                
                all_results.append({
                    'strategy': strategy,
                    'confidence': conf,
                    **roi_result
                })
    
    # Find best strategy
    if all_results:
        results_df = pd.DataFrame(all_results)
        best_idx = results_df['roi'].idxmax()
        best = results_df.loc[best_idx]
        
        logger.info("\n" + "="*80)
        logger.info("BEST STRATEGY")
        logger.info("="*80)
        logger.info("Strategy: {best['strategy'].upper()}")
        logger.info("Confidence Threshold: >= {best['confidence']:.2f}")
        logger.info("Total Bets: {best['total_bets']}")
        logger.info("Wins: {best['wins']}, Losses: {best['losses']}")
        logger.info("Win Rate: {best['win_rate']:.1f}%")
        logger.info("Average Odds: {best['avg_odds']:.2f}")
        logger.info("Total Profit: ${best['total_profit']:.2f}")
        logger.info("ROI: {best['roi']:.2f}%")
        
        # Save detailed results
        output_path = f'{config.RESULTS_DIR}/roi_analysis.csv'
        results_df.to_csv(output_path, index=False)
        logger.info("\nDetailed results saved to: {output_path}")
        
        # Save best strategy results
        best_roi = calculate_roi(
            predictions, probabilities, actual_outcomes,
            odds_f1, odds_f2,
            bet_amount=100,
            min_confidence=best['confidence'],
            strategy=best['strategy']
        )
        
        if 'results' in best_roi:
            best_results_path = f'{config.RESULTS_DIR}/best_strategy_bets.csv'
            best_roi['results'].to_csv(best_results_path, index=False)
            logger.info("Best strategy bet details saved to: {best_results_path}")
    
    # Analyze missing odds impact
    logger.info("\n" + "="*80)
    logger.info("MISSING ODDS ANALYSIS")
    logger.info("="*80)
    
    has_odds = test_data['f_1_odds'].notna()
    no_odds = test_data['f_1_odds'].isna()
    
    if has_odds.sum() > 0:
        pred_with_odds = predictions[has_odds]
        actual_with_odds = actual_outcomes[has_odds]
        accuracy_with_odds = (pred_with_odds == actual_with_odds).mean() * 100
        
        logger.info("\nFights WITH odds ({has_odds.sum()}):")
        logger.info("  Model Accuracy: {accuracy_with_odds:.2f}%")
    
    if no_odds.sum() > 0:
        pred_no_odds = predictions[no_odds]
        actual_no_odds = actual_outcomes[no_odds]
        accuracy_no_odds = (pred_no_odds == actual_no_odds).mean() * 100
        
        logger.info("\nFights WITHOUT odds ({no_odds.sum()}):")
        logger.info("  Model Accuracy: {accuracy_no_odds:.2f}%")
    
    logger.info("\n" + "="*80)
    logger.info("ROI ANALYSIS COMPLETE")
    logger.info("="*80)


if __name__ == "__main__":
    analyze_roi()

