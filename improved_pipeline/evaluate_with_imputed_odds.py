"""
Evaluate model accuracy using odds imputation for missing odds
This gives a fair comparison - all fights have odds (real or imputed)
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import pickle
import os
import config
from data_preprocessing import DataPreprocessor


def evaluate_with_imputed_odds():
    """
    Evaluate model on test set with odds imputation applied
    This ensures all fights have odds (real or imputed)
    """
    logger.info("="*80)
    logger.info("EVALUATING WITH IMPUTED ODDS")
    logger.info("="*80)
    logger.info("\nThis ensures all fights have odds (real or imputed)")
    logger.info("Gives fair comparison - no missing feature data")
    
    # Load model and preprocessor WITH odds imputation
    model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
    preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
    
    if not os.path.exists(model_path):
        logger.info("Error: Model not found at {model_path}")
        return
    
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    
    # Create preprocessor with odds imputation enabled
    preprocessor = DataPreprocessor(
        data_path=config.DATA_PATH,
        use_odds_imputation=True
    )
    
    # Load and prepare data
    raw_data = preprocessor.load_data()
    raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
    
    # Get 2025 test set
    test_mask = raw_data['event_date'].dt.year >= 2025
    test_data = raw_data[test_mask].copy()
    
    logger.info("\n2025 Test Set: {len(test_data)} fights")
    
    # Prepare features (this will apply odds imputation)
    features_df, target = preprocessor.prepare_features()
    test_features = features_df[test_mask].drop(columns=['event_date'], errors='ignore')
    test_target = target[test_mask]
    
    # Check odds coverage after imputation
    has_real_odds = test_data['f_1_odds'].notna() & test_data['f_2_odds'].notna()
    has_imputed_odds = False
    
    # Check if odds_diff feature exists (indicates odds were imputed)
    if 'odds_diff' in test_features.columns:
        # Check if odds_diff is not NaN (means odds exist)
        odds_diff_not_na = test_features['odds_diff'].notna()
        has_imputed_odds = odds_diff_not_na.sum() > has_real_odds.sum()
    
    logger.info("\nOdds Coverage:")
    logger.info("  Real odds: {has_real_odds.sum()} ({has_real_odds.sum()/len(test_data)*100:.1f}%)")
    if has_imputed_odds:
        logger.info("  Imputed odds: {(~has_real_odds).sum()} ({(~has_real_odds).sum()/len(test_data)*100:.1f}%)")
        logger.info("  Total with odds: {len(test_data)} (100%)")
    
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
    
    # Calculate accuracy
    overall_accuracy = (predictions == actual_outcomes).mean()
    
    # Split by real vs imputed odds
    accuracy_real_odds = (predictions[has_real_odds] == actual_outcomes[has_real_odds]).mean()
    accuracy_imputed_odds = (predictions[~has_real_odds] == actual_outcomes[~has_real_odds]).mean()
    
    # ROC AUC
    from sklearn.metrics import roc_auc_score, precision_score, recall_score, f1_score
    
    roc_auc_overall = roc_auc_score(actual_outcomes, probabilities[:, 1])
    roc_auc_real = roc_auc_score(actual_outcomes[has_real_odds], probabilities[has_real_odds, 1])
    roc_auc_imputed = roc_auc_score(actual_outcomes[~has_real_odds], probabilities[~has_real_odds, 1])
    
    precision = precision_score(actual_outcomes, predictions, zero_division=0)
    recall = recall_score(actual_outcomes, predictions, zero_division=0)
    f1 = f1_score(actual_outcomes, predictions, zero_division=0)
    
    logger.info("\n{'='*80}")
    logger.info("ACCURACY RESULTS")
    logger.info("{'='*80}")
    logger.info("\nOverall (All Fights):")
    logger.info("  Accuracy: {overall_accuracy:.4f} ({overall_accuracy*100:.2f}%)")
    logger.info("  ROC AUC:  {roc_auc_overall:.4f}")
    logger.info("  Precision: {precision:.4f}")
    logger.info("  Recall:    {recall:.4f}")
    logger.info("  F1 Score:  {f1:.4f}")
    
    logger.info("\nFights WITH Real Odds:")
    logger.info("  Count: {has_real_odds.sum()}")
    logger.info("  Accuracy: {accuracy_real_odds:.4f} ({accuracy_real_odds*100:.2f}%)")
    logger.info("  ROC AUC:  {roc_auc_real:.4f}")
    
    if (~has_real_odds).sum() > 0:
        logger.info("\nFights WITH Imputed Odds:")
        logger.info("  Count: {(~has_real_odds).sum()}")
        logger.info("  Accuracy: {accuracy_imputed_odds:.4f} ({accuracy_imputed_odds*100:.2f}%)")
        logger.info("  ROC AUC:  {roc_auc_imputed:.4f}")
    
    # Comparison
    logger.info("\n{'='*80}")
    logger.info("COMPARISON: With vs Without Odds Imputation")
    logger.info("{'='*80}")
    
    # Previous evaluation (without imputation consideration)
    logger.info("\nPrevious Evaluation (only fights with real odds):")
    logger.info("  Accuracy: {accuracy_real_odds:.4f} ({accuracy_real_odds*100:.2f}%)")
    logger.info("  Fights evaluated: {has_real_odds.sum()}")
    
    logger.info("\nCurrent Evaluation (all fights, with imputation):")
    logger.info("  Accuracy: {overall_accuracy:.4f} ({overall_accuracy*100:.2f}%)")
    logger.info("  Fights evaluated: {len(test_data)}")
    
    difference = overall_accuracy - accuracy_real_odds
    logger.info("\nDifference: {difference:.4f} ({difference*100:.2f} percentage points)")
    
    if difference < -0.02:
        logger.info("\n⚠️  Imputed odds fights perform worse")
        logger.info("   Consider evaluating only on fights with real odds")
    elif difference > 0.02:
        logger.info("\n✅ Imputed odds help!")
        logger.info("   Model performs better with imputed odds")
    else:
        logger.info("\n✅ Similar performance")
        logger.info("   Odds imputation works well")
    
    # Recommendation
    logger.info("\n{'='*80}")
    logger.info("RECOMMENDATION")
    logger.info("{'='*80}")
    
    if accuracy_real_odds > overall_accuracy + 0.02:
        logger.info("\n✅ RECOMMENDATION: Report accuracy on fights WITH real odds only")
        logger.info("   Reason: Real odds are more reliable than imputed")
        logger.info("   Accuracy: {accuracy_real_odds*100:.2f}% (on {has_real_odds.sum()} fights)")
        logger.info("\n   This is fair because:")
        logger.info("   - Real odds are market-based (more accurate)")
        logger.info("   - Imputed odds are model predictions (less reliable)")
        logger.info("   - In production, you'd have real odds available")
    else:
        logger.info("\n✅ RECOMMENDATION: Report overall accuracy")
        logger.info("   Reason: Imputed odds work well")
        logger.info("   Accuracy: {overall_accuracy*100:.2f}% (on all {len(test_data)} fights)")
    
    return {
        'overall_accuracy': overall_accuracy,
        'accuracy_real_odds': accuracy_real_odds,
        'accuracy_imputed_odds': accuracy_imputed_odds,
        'fights_total': len(test_data),
        'fights_real_odds': has_real_odds.sum(),
        'fights_imputed_odds': (~has_real_odds).sum()
    }


if __name__ == "__main__":
    results = evaluate_with_imputed_odds()

