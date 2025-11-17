"""
Predict Sean O'Malley vs Merab Dvalishvili
Using the safe pipeline with validation
"""
import sys
from utils.logger import get_logger
logger = get_logger(__name__)
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from new_pipeline.safe_predictor import SafePredictor

def main():
    logger.info("="*80)
    logger.info("PREDICTING: Sean O'Malley vs Merab Dvalishvili")
    logger.info("="*80)
    
    # Initialize predictor (validates data loading)
    predictor = SafePredictor()
    
    # Check if fighters exist
    logger.info("\nChecking fighters in dataset...")
    
    # Try to find fighters
    try:
        f1_stats = predictor.stats_extractor.extract_fighter_stats('Sean O\'Malley')
        logger.info("  ✅ Found: Sean O'Malley")
    except ValueError as e:
        logger.info("  ❌ Sean O'Malley not found: {e}")
        # Try variations
        try:
            f1_stats = predictor.stats_extractor.extract_fighter_stats('Suga Sean O\'Malley')
            logger.info("  ✅ Found: Suga Sean O'Malley")
        except (ValueError, KeyError):
            logger.info("  ❌ Could not find Sean O'Malley")
            return
    
    try:
        f2_stats = predictor.stats_extractor.extract_fighter_stats('Merab Dvalishvili')
        logger.info("  ✅ Found: Merab Dvalishvili")
    except ValueError as e:
        logger.info("  ❌ Merab Dvalishvili not found: {e}")
        return
    
    # Make prediction
    # Note: No odds provided - will use imputed odds if needed
    result = predictor.predict_fight(
        f1_name='Sean O\'Malley',
        f2_name='Merab Dvalishvili',
        event_date='2025-12-01',  # Placeholder date
        event_name='UFC Event',
        f1_odds=None,  # No odds provided
        f2_odds=None,  # No odds provided
    )
    
    # Display results
    logger.info("\n" + "="*80)
    logger.info("PREDICTION RESULTS")
    logger.info("="*80)
    
    logger.info("\nPredicted Winner: {result['predicted_winner']}")
    logger.info("Confidence: {result['confidence']:.1%}")
    logger.info("\nProbabilities:")
    logger.info("  Sean O'Malley: {result['prob_f1_win']:.1%}")
    logger.info("  Merab Dvalishvili: {result['prob_f2_win']:.1%}")
    
    logger.info(f"\n" + "="*80)
    logger.info("FIGHTER STATS (VALIDATED)")
    logger.info("="*80)
    
    logger.info("\nSean O'Malley:")
    logger.info("  Record: {result['f1_stats'].wins}-{result['f1_stats'].losses}-{result['f1_stats'].draws}")
    logger.info("  Total Fights: {result['f1_stats'].total_fights}")
    logger.info("  Win %: {result['f1_stats'].win_pct:.1%}")
    logger.info("  Takedowns/15min: {result['f1_stats'].td_avg:.2f}")
    logger.info("  Strikes/min: {result['f1_stats'].slpm:.2f}")
    logger.info("  Strike Accuracy: {result['f1_stats'].str_acc:.1%}")
    
    logger.info("\nMerab Dvalishvili:")
    logger.info("  Record: {result['f2_stats'].wins}-{result['f2_stats'].losses}-{result['f2_stats'].draws}")
    logger.info("  Total Fights: {result['f2_stats'].total_fights}")
    logger.info("  Win %: {result['f2_stats'].win_pct:.1%}")
    logger.info("  Takedowns/15min: {result['f2_stats'].td_avg:.2f}")
    logger.info("  Strikes/min: {result['f2_stats'].slpm:.2f}")
    logger.info("  Strike Accuracy: {result['f2_stats'].str_acc:.1%}")
    
    logger.info(f"\n" + "="*80)
    logger.info("KEY DIFFERENCES")
    logger.info("="*80)
    
    win_pct_diff = result['f1_stats'].win_pct - result['f2_stats'].win_pct
    td_diff = result['f1_stats'].td_avg - result['f2_stats'].td_avg
    slpm_diff = result['f1_stats'].slpm - result['f2_stats'].slpm
    
    f1_name_short = "O'Malley"
    f2_name_short = "Merab"
    logger.info("\nWin %: {f1_name_short if win_pct_diff > 0 else f2_name_short} has {abs(win_pct_diff):.1%} advantage")
    logger.info("Takedowns: {f1_name_short if td_diff > 0 else f2_name_short} averages {abs(td_diff):.2f} more per 15min")
    logger.info("Striking Volume: {f1_name_short if slpm_diff > 0 else f2_name_short} strikes {abs(slpm_diff):.2f} more per minute")
    
    logger.info(f"\n" + "="*80)
    logger.info("VALIDATION LOG")
    logger.info("="*80)
    for log_entry in result['validation_log']:
        logger.info("  {log_entry}")
    
    logger.info(f"\n" + "="*80)
    logger.info("⚠️  NOTE: No betting odds provided")
    logger.info("="*80)
    logger.info("To get betting recommendations, provide odds:")
    logger.info("  f1_odds: Decimal odds for O'Malley")
    logger.info("  f2_odds: Decimal odds for Merab")
    logger.info("\nExample:")
    logger.info("  f1_odds=2.50  # O'Malley")
    logger.info("  f2_odds=1.57  # Merab")

if __name__ == '__main__':
    main()

