"""
Comprehensive ROI Analysis for 2024 Test Set
Tests the same strategies as 2025 for comparison
This will show if 2025 was indeed unusual (hard for favorites)
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import pickle
import os
import src.data.config
from src.data.data_preprocessing import DataPreprocessor


def calculate_roi_strategy(df: pd.DataFrame, probabilities: np.ndarray, 
                          strategy: str, confidence_threshold: float = 0.0,
                          bet_amount: float = 100.0) -> dict:
    """
    Calculate ROI for a specific betting strategy
    
    Strategies:
    - 'all': Bet on predicted winner (model's highest probability)
    - 'value': Bet when model probability > implied probability + margin
    - 'favorite': Bet on favorite (lower odds) when model is confident
    - 'underdog': Bet on underdog (higher odds) when model is confident
    """
    odds_f1 = pd.to_numeric(df['f_1_odds'], errors='coerce')
    odds_f2 = pd.to_numeric(df['f_2_odds'], errors='coerce')
    actual_outcomes = (df['winner'] == df['f_1_name']).astype(int)
    
    bets = []
    total_wagered = 0
    total_profit = 0
    
    for idx in range(len(df)):
        if pd.isna(odds_f1.iloc[idx]) or pd.isna(odds_f2.iloc[idx]):
            continue
        
        f1_odds = odds_f1.iloc[idx]
        f2_odds = odds_f2.iloc[idx]
        prob_f1 = probabilities[idx, 1]
        prob_f2 = 1 - prob_f1
        actual = actual_outcomes.iloc[idx]
        
        # Calculate implied probabilities
        f1_implied = 1 / (f1_odds + 1)
        f2_implied = 1 / (f2_odds + 1)
        
        bet_on = None
        bet_odds = None
        predicted_prob = None
        implied_prob = None
        
        if strategy == 'all':
            # Bet on predicted winner if confident enough
            if prob_f1 >= confidence_threshold and prob_f1 > prob_f2:
                bet_on = 'f1'
                bet_odds = f1_odds
                predicted_prob = prob_f1
                implied_prob = f1_implied
            elif prob_f2 >= confidence_threshold and prob_f2 > prob_f1:
                bet_on = 'f2'
                bet_odds = f2_odds
                predicted_prob = prob_f2
                implied_prob = f2_implied
                
        elif strategy == 'value':
            # Value betting: bet when model probability > implied probability + margin
            margin = 0.05  # 5% margin
            if prob_f1 > f1_implied + margin and prob_f1 >= confidence_threshold:
                bet_on = 'f1'
                bet_odds = f1_odds
                predicted_prob = prob_f1
                implied_prob = f1_implied
            elif prob_f2 > f2_implied + margin and prob_f2 >= confidence_threshold:
                bet_on = 'f2'
                bet_odds = f2_odds
                predicted_prob = prob_f2
                implied_prob = f2_implied
                
        elif strategy == 'favorite':
            # Bet on favorite (lower odds) when model is confident
            if f1_odds < f2_odds and prob_f1 >= confidence_threshold:
                bet_on = 'f1'
                bet_odds = f1_odds
                predicted_prob = prob_f1
                implied_prob = f1_implied
            elif f2_odds < f1_odds and prob_f2 >= confidence_threshold:
                bet_on = 'f2'
                bet_odds = f2_odds
                predicted_prob = prob_f2
                implied_prob = f2_implied
                
        elif strategy == 'underdog':
            # Bet on underdog (higher odds) when model is confident
            if f1_odds > f2_odds and prob_f1 >= confidence_threshold:
                bet_on = 'f1'
                bet_odds = f1_odds
                predicted_prob = prob_f1
                implied_prob = f1_implied
            elif f2_odds > f1_odds and prob_f2 >= confidence_threshold:
                bet_on = 'f2'
                bet_odds = f2_odds
                predicted_prob = prob_f2
                implied_prob = f2_implied
        
        if bet_on is None:
            continue
        
        # Place bet
        total_wagered += bet_amount
        
        # Determine result
        if bet_on == 'f1':
            won = (actual == 1)
        else:
            won = (actual == 0)
        
        if won:
            profit = bet_amount * bet_odds
            total_profit += profit
            result = 'win'
        else:
            profit = -bet_amount
            total_profit += profit
            result = 'loss'
        
        bets.append({
            'bet_on': bet_on,
            'bet_amount': bet_amount,
            'profit': profit,
            'odds': bet_odds,
            'predicted_prob': predicted_prob,
            'implied_prob': implied_prob,
            'actual': result
        })
    
    # Calculate metrics
    total_bets = len(bets)
    wins = sum(1 for b in bets if b['actual'] == 'win')
    losses = total_bets - wins
    win_rate = (wins / total_bets * 100) if total_bets > 0 else 0
    avg_odds = np.mean([b['odds'] for b in bets]) if bets else 0
    roi = (total_profit / total_wagered * 100) if total_wagered > 0 else 0
    
    return {
        'strategy': strategy,
        'confidence': confidence_threshold,
        'total_bets': total_bets,
        'total_profit': total_profit,
        'total_wagered': total_wagered,
        'roi': roi,
        'win_rate': win_rate,
        'avg_odds': avg_odds,
        'wins': wins,
        'losses': losses,
        'results': pd.DataFrame(bets)
    }


def comprehensive_roi_analysis_2024():
    """Run comprehensive ROI analysis on 2024 test set with all strategies"""
    logger.info("="*80)
    logger.info("COMPREHENSIVE ROI ANALYSIS - 2024 TEST SET (REFERENCE)")
    logger.info("="*80)
    logger.info("\nTesting same strategies as 2025 for comparison...")
    
    # Load model and preprocessor
    model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
    preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
    
    if not os.path.exists(model_path):
        logger.info("Error: Model not found at {model_path}")
        return None
    
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    
    with open(preprocessor_path, 'rb') as f:
        preprocessor = pickle.load(f)
    
    # Load raw data
    raw_data = pd.read_csv(config.DATA_PATH)
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    
    # Get 2024 test set (not 2025!)
    test_mask = (raw_data['event_date'].dt.year == 2024)
    test_data = raw_data[test_mask].copy().sort_values('event_date')
    
    # Prepare features
    features_df, target = preprocessor.prepare_features()
    test_features = features_df[test_mask].drop(columns=['event_date'], errors='ignore')
    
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
    probabilities = model.predict_proba(test_features)
    
    # Filter to fights with odds
    has_odds = test_data['f_1_odds'].notna() & test_data['f_2_odds'].notna()
    test_data_with_odds = test_data[has_odds].reset_index(drop=True)
    probabilities_with_odds = probabilities[has_odds]
    
    logger.info("\nTotal 2024 fights: {len(test_data)}")
    logger.info("Fights with odds: {len(test_data_with_odds)}")
    
    # Test all strategies with different confidence thresholds
    strategies = ['all', 'value', 'favorite', 'underdog']
    confidence_levels = [0.0, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80]
    
    results = []
    
    logger.info("\n" + "="*80)
    logger.info("TESTING ALL STRATEGIES...")
    logger.info("="*80)
    
    for strategy in strategies:
        logger.info("\n📊 Testing {strategy.upper()} strategy...")
        for conf in confidence_levels:
            result = calculate_roi_strategy(
                test_data_with_odds, 
                probabilities_with_odds,
                strategy=strategy,
                confidence_threshold=conf,
                bet_amount=100.0
            )
            results.append(result)
            
            # Print summary
            logger.info(f"  Confidence >= {conf:.0%}: "
                  f"{result['total_bets']:3d} bets | "
                  f"ROI: {result['roi']:6.2f}% | "
                  f"Win Rate: {result['win_rate']:5.1f}% | "
                  f"Profit: ${result['total_profit']:8.2f}")
    
    # Create results DataFrame
    results_df = pd.DataFrame([{
        'strategy': r['strategy'],
        'confidence': r['confidence'],
        'total_bets': r['total_bets'],
        'total_profit': r['total_profit'],
        'total_wagered': r['total_wagered'],
        'roi': r['roi'],
        'win_rate': r['win_rate'],
        'avg_odds': r['avg_odds'],
        'wins': r['wins'],
        'losses': r['losses']
    } for r in results])
    
    # Save results
    output_path = f'{config.RESULTS_DIR}/roi_analysis_2024_all_strategies.csv'
    results_df.to_csv(output_path, index=False)
    logger.info("\n✅ Results saved to: {output_path}")
    
    # Find best strategies
    logger.info("\n" + "="*80)
    logger.info("BEST STRATEGIES (by ROI)")
    logger.info("="*80)
    
    # Filter to strategies with at least 10 bets
    valid_results = results_df[results_df['total_bets'] >= 10].copy()
    
    if len(valid_results) > 0:
        # Top 10 by ROI
        top_10 = valid_results.nlargest(10, 'roi')
        logger.info("\nTop 10 Strategies:")
        logger.info("-"*80)
        logger.info("{'Strategy':<12} {'Conf':<8} {'Bets':<6} {'ROI':<10} {'Win%':<8} {'Profit':<12}")
        logger.info("-"*80)
        for _, row in top_10.iterrows():
            logger.info(f"{row['strategy']:<12} {row['confidence']:>6.0%} "
                  f"{int(row['total_bets']):>5} "
                  f"{row['roi']:>8.2f}% "
                  f"{row['win_rate']:>6.1f}% "
                  f"${row['total_profit']:>10.2f}")
        
        # Best strategy overall
        best = valid_results.loc[valid_results['roi'].idxmax()]
        logger.info("\n" + "="*80)
        logger.info("🏆 BEST STRATEGY FOR 2024:")
        logger.info("="*80)
        logger.info("Strategy: {best['strategy'].upper()}")
        logger.info("Confidence Threshold: >= {best['confidence']:.0%}")
        logger.info("Total Bets: {int(best['total_bets'])}")
        logger.info("Wins: {int(best['wins'])} | Losses: {int(best['losses'])}")
        logger.info("Win Rate: {best['win_rate']:.1f}%")
        logger.info("Average Odds: {best['avg_odds']:.2f}")
        logger.info("Total Wagered: ${best['total_wagered']:,.2f}")
        logger.info("Total Profit: ${best['total_profit']:+,.2f}")
        logger.info("ROI: {best['roi']:.2f}%")
        
        # Save best strategy bets
        best_result = next(r for r in results if 
                          r['strategy'] == best['strategy'] and 
                          r['confidence'] == best['confidence'])
        best_bets_path = f'{config.RESULTS_DIR}/best_strategy_2024_bets.csv'
        best_result['results'].to_csv(best_bets_path, index=False)
        logger.info("\n✅ Best strategy bets saved to: {best_bets_path}")
        
        # Strategy comparison
        logger.info("\n" + "="*80)
        logger.info("STRATEGY COMPARISON (Best ROI for each strategy)")
        logger.info("="*80)
        for strategy in strategies:
            strategy_results = valid_results[valid_results['strategy'] == strategy]
            if len(strategy_results) > 0:
                best_strategy = strategy_results.loc[strategy_results['roi'].idxmax()]
                logger.info("\n{strategy.upper()}:")
                logger.info("  Best Confidence: >= {best_strategy['confidence']:.0%}")
                logger.info("  ROI: {best_strategy['roi']:.2f}%")
                logger.info("  Bets: {int(best_strategy['total_bets'])}")
                logger.info("  Win Rate: {best_strategy['win_rate']:.1f}%")
                logger.info("  Profit: ${best_strategy['total_profit']:+,.2f}")
    
    # Compare with 2025 if available
    logger.info("\n" + "="*80)
    logger.info("COMPARISON: 2024 vs 2025")
    logger.info("="*80)
    
    # Try to load 2025 results
    roi_2025_path = f'{config.RESULTS_DIR}/roi_analysis_2025_all_strategies.csv'
    if os.path.exists(roi_2025_path):
        roi_2025 = pd.read_csv(roi_2025_path)
        roi_2025_valid = roi_2025[roi_2025['total_bets'] >= 10].copy()
        
        logger.info("\nComparing best strategies:")
        logger.info("-"*80)
        logger.info("{'Strategy':<12} {'Year':<6} {'Conf':<8} {'ROI':<10} {'Win%':<8} {'Bets':<6}")
        logger.info("-"*80)
        
        for strategy in strategies:
            # 2024 best
            strategy_2024 = valid_results[valid_results['strategy'] == strategy]
            strategy_2025 = roi_2025_valid[roi_2025_valid['strategy'] == strategy]
            
            if len(strategy_2024) > 0:
                best_2024 = strategy_2024.loc[strategy_2024['roi'].idxmax()]
                logger.info(f"{strategy:<12} {'2024':<6} {best_2024['confidence']:>6.0%} "
                      f"{best_2024['roi']:>8.2f}% "
                      f"{best_2024['win_rate']:>6.1f}% "
                      f"{int(best_2024['total_bets']):>5}")
            
            if len(strategy_2025) > 0:
                best_2025 = strategy_2025.loc[strategy_2025['roi'].idxmax()]
                logger.info(f"{strategy:<12} {'2025':<6} {best_2025['confidence']:>6.0%} "
                      f"{best_2025['roi']:>8.2f}% "
                      f"{best_2025['win_rate']:>6.1f}% "
                      f"{int(best_2025['total_bets']):>5}")
        
        # Key comparison: Favorite vs Underdog
        logger.info("\n" + "-"*80)
        logger.info("KEY FINDING: Favorite vs Underdog Performance")
        logger.info("-"*80)
        
        favorite_2024 = valid_results[valid_results['strategy'] == 'favorite']
        underdog_2024 = valid_results[valid_results['strategy'] == 'underdog']
        favorite_2025 = roi_2025_valid[roi_2025_valid['strategy'] == 'favorite']
        underdog_2025 = roi_2025_valid[roi_2025_valid['strategy'] == 'underdog']
        
        if len(favorite_2024) > 0 and len(underdog_2024) > 0:
            best_fav_2024 = favorite_2024.loc[favorite_2024['roi'].idxmax()]
            best_und_2024 = underdog_2024.loc[underdog_2024['roi'].idxmax()]
            
            logger.info("\n2024:")
            logger.info("  Favorite ROI: {best_fav_2024['roi']:.2f}%")
            logger.info("  Underdog ROI: {best_und_2024['roi']:.2f}%")
            if best_fav_2024['roi'] > best_und_2024['roi']:
                logger.info("  ✅ Favorites performed better in 2024 (normal year)")
            else:
                logger.info("  ⚠️  Underdogs performed better in 2024 too!")
        
        if len(favorite_2025) > 0 and len(underdog_2025) > 0:
            best_fav_2025 = favorite_2025.loc[favorite_2025['roi'].idxmax()]
            best_und_2025 = underdog_2025.loc[underdog_2025['roi'].idxmax()]
            
            logger.info("\n2025:")
            logger.info("  Favorite ROI: {best_fav_2025['roi']:.2f}%")
            logger.info("  Underdog ROI: {best_und_2025['roi']:.2f}%")
            if best_und_2025['roi'] > best_fav_2025['roi']:
                logger.info("  ✅ Underdogs performed MUCH better in 2025 (unusual year!)")
                logger.info("  Difference: {best_und_2025['roi'] - best_fav_2025['roi']:.2f}% ROI advantage")
    
    return results_df


if __name__ == "__main__":
    results = comprehensive_roi_analysis_2024()
    logger.info("\n✅ ROI analysis complete!")

