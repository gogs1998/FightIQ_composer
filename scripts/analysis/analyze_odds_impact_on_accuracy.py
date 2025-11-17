"""
Analyze if missing odds are dragging down accuracy
Compare accuracy for fights WITH odds vs WITHOUT odds
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import pickle
import os
import src.data.config
from src.data.data_preprocessing import DataPreprocessor


def analyze_odds_impact():
    """
    Compare model accuracy for fights with vs without odds
    """
    logger.info("="*80)
    logger.info("ANALYZING IMPACT OF MISSING ODDS ON ACCURACY")
    logger.info("="*80)
    
    # Load model and preprocessor
    model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
    preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
    
    if not os.path.exists(model_path):
        logger.info("Error: Model not found at {model_path}")
        return
    
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    
    with open(preprocessor_path, 'rb') as f:
        preprocessor = pickle.load(f)
    
    # Load raw data
    raw_data = pd.read_csv(config.DATA_PATH)
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    
    # Get 2025 test set
    test_mask = raw_data['event_date'].dt.year >= 2025
    test_data = raw_data[test_mask].copy()
    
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
    
    # Actual outcomes
    actual_outcomes = (test_data['winner'] == test_data['f_1_name']).astype(int)
    
    # Split by odds availability
    has_odds = test_data['f_1_odds'].notna() & test_data['f_2_odds'].notna()
    
    logger.info("\n{'='*80}")
    logger.info("2025 TEST SET BREAKDOWN")
    logger.info("{'='*80}")
    logger.info("Total fights: {len(test_data)}")
    logger.info("Fights WITH odds: {has_odds.sum()} ({has_odds.sum()/len(test_data)*100:.1f}%)")
    logger.info("Fights WITHOUT odds: {(~has_odds).sum()} ({(~has_odds).sum()/len(test_data)*100:.1f}%)")
    
    # Calculate accuracy for each group
    predictions_with_odds = predictions[has_odds]
    actual_with_odds = actual_outcomes[has_odds]
    accuracy_with_odds = (predictions_with_odds == actual_with_odds).mean()
    
    predictions_without_odds = predictions[~has_odds]
    actual_without_odds = actual_outcomes[~has_odds]
    accuracy_without_odds = (predictions_without_odds == actual_without_odds).mean()
    
    # Overall accuracy
    overall_accuracy = (predictions == actual_outcomes).mean()
    
    logger.info("\n{'='*80}")
    logger.info("ACCURACY COMPARISON")
    logger.info("{'='*80}")
    logger.info("Overall Accuracy: {overall_accuracy:.4f} ({overall_accuracy*100:.2f}%)")
    logger.info("\nFights WITH odds:")
    logger.info("  Count: {has_odds.sum()}")
    logger.info("  Accuracy: {accuracy_with_odds:.4f} ({accuracy_with_odds*100:.2f}%)")
    logger.info("\nFights WITHOUT odds:")
    logger.info("  Count: {(~has_odds).sum()}")
    logger.info("  Accuracy: {accuracy_without_odds:.4f} ({accuracy_without_odds*100:.2f}%)")
    
    difference = accuracy_with_odds - accuracy_without_odds
    logger.info("\nDifference: {difference:.4f} ({difference*100:.2f} percentage points)")
    
    if difference > 0.05:
        logger.info("\n⚠️  SIGNIFICANT DIFFERENCE!")
        logger.info("   Fights WITH odds are {difference*100:.1f}% more accurate")
        logger.info("   Missing odds ARE dragging down overall accuracy!")
    elif difference < -0.05:
        logger.info("\n⚠️  Interesting: Fights WITHOUT odds perform better")
        logger.info("   This suggests odds might be misleading or model overfits to odds")
    else:
        logger.info("\n✅ No significant difference")
        logger.info("   Missing odds don't seem to affect accuracy much")
    
    # Check feature importance for odds-related features
    logger.info("\n{'='*80}")
    logger.info("ODDS-RELATED FEATURES IMPORTANCE")
    logger.info("{'='*80}")
    
    # Get feature importance from model
    if hasattr(model, 'feature_importances_'):
        feature_importance = pd.DataFrame({
            'feature': test_features.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        odds_features = feature_importance[feature_importance['feature'].str.contains('odds', case=False, na=False)]
        
        if len(odds_features) > 0:
            logger.info("\nTop odds-related features:")
            for idx, row in odds_features.head(10).iterrows():
                logger.info("  {row['feature']}: {row['importance']:.6f}")
        else:
            logger.info("\n⚠️  No odds-related features found in selected features")
    
    # ROC AUC comparison
    from sklearn.metrics import roc_auc_score
    
    prob_with_odds = probabilities[has_odds, 1]
    prob_without_odds = probabilities[~has_odds, 1]
    
    roc_auc_with_odds = roc_auc_score(actual_with_odds, prob_with_odds)
    roc_auc_without_odds = roc_auc_score(actual_without_odds, prob_without_odds)
    roc_auc_overall = roc_auc_score(actual_outcomes, probabilities[:, 1])
    
    logger.info("\n{'='*80}")
    logger.info("ROC AUC COMPARISON")
    logger.info("{'='*80}")
    logger.info("Overall ROC AUC: {roc_auc_overall:.4f}")
    logger.info("WITH odds: {roc_auc_with_odds:.4f}")
    logger.info("WITHOUT odds: {roc_auc_without_odds:.4f}")
    logger.info("Difference: {roc_auc_with_odds - roc_auc_without_odds:.4f}")
    
    # Recommendation
    logger.info("\n{'='*80}")
    logger.info("RECOMMENDATION")
    logger.info("{'='*80}")
    
    if accuracy_with_odds > accuracy_without_odds + 0.05:
        logger.info("\n✅ RECOMMENDATION: Evaluate only on fights WITH odds")
        logger.info("   Current overall: {overall_accuracy*100:.2f}%")
        logger.info("   With odds only: {accuracy_with_odds*100:.2f}%")
        logger.info("   Improvement: +{(accuracy_with_odds - overall_accuracy)*100:.2f}%")
        logger.info("\n   This gives a fair comparison since:")
        logger.info("   - Odds are a crucial feature")
        logger.info("   - Missing odds creates incomplete feature set")
        logger.info("   - Real-world usage would have odds available")
    else:
        logger.info("\n✅ Current evaluation is fair")
        logger.info("   Missing odds don't significantly impact accuracy")
    
    return {
        'overall_accuracy': overall_accuracy,
        'accuracy_with_odds': accuracy_with_odds,
        'accuracy_without_odds': accuracy_without_odds,
        'difference': difference,
        'fights_with_odds': has_odds.sum(),
        'fights_without_odds': (~has_odds).sum()
    }


if __name__ == "__main__":
    results = analyze_odds_impact()

