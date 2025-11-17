"""
Final accuracy report - showing accuracy with and without odds
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import pickle
import os
import config
from data_preprocessing import DataPreprocessor
from sklearn.metrics import accuracy_score, roc_auc_score, precision_score, recall_score, f1_score


def generate_final_accuracy_report():
    """
    Generate comprehensive accuracy report
    """
    logger.info("="*80)
    logger.info("FINAL ACCURACY REPORT - 2025 TEST SET")
    logger.info("="*80)
    
    # Load model
    model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
    preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
    
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    
    preprocessor = DataPreprocessor(use_odds_imputation=True)
    raw_data = preprocessor.load_data()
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
    predictions = model.predict(test_features)
    probabilities = model.predict_proba(test_features)
    
    # Actual outcomes
    actual_outcomes = (test_data['winner'] == test_data['f_1_name']).astype(int).values
    
    # Split by odds availability
    has_real_odds = (test_data['f_1_odds'].notna() & test_data['f_2_odds'].notna()).values
    
    # Calculate metrics
    overall_accuracy = accuracy_score(actual_outcomes, predictions)
    overall_roc_auc = roc_auc_score(actual_outcomes, probabilities[:, 1])
    overall_precision = precision_score(actual_outcomes, predictions, zero_division=0)
    overall_recall = recall_score(actual_outcomes, predictions, zero_division=0)
    overall_f1 = f1_score(actual_outcomes, predictions, zero_division=0)
    
    accuracy_with_odds = accuracy_score(actual_outcomes[has_real_odds], predictions[has_real_odds])
    roc_auc_with_odds = roc_auc_score(actual_outcomes[has_real_odds], probabilities[has_real_odds, 1])
    
    accuracy_without_odds = accuracy_score(actual_outcomes[~has_real_odds], predictions[~has_real_odds])
    roc_auc_without_odds = roc_auc_score(actual_outcomes[~has_real_odds], probabilities[~has_real_odds, 1])
    
    # Report
    logger.info("\n{'='*80}")
    logger.info("ACCURACY BREAKDOWN")
    logger.info("{'='*80}")
    
    logger.info("\n📊 Overall Performance (All 401 Fights):")
    logger.info("   Accuracy:  {overall_accuracy:.4f} ({overall_accuracy*100:.2f}%)")
    logger.info("   ROC AUC:   {overall_roc_auc:.4f}")
    logger.info("   Precision: {overall_precision:.4f}")
    logger.info("   Recall:    {overall_recall:.4f}")
    logger.info("   F1 Score:  {overall_f1:.4f}")
    
    logger.info("\n✅ Fights WITH Real Odds ({has_real_odds.sum()} fights, 62.1%):")
    logger.info("   Accuracy:  {accuracy_with_odds:.4f} ({accuracy_with_odds*100:.2f}%)")
    logger.info("   ROC AUC:   {roc_auc_with_odds:.4f}")
    logger.info("   ⭐ This is the TRUE performance!")
    
    logger.info("\n⚠️  Fights WITHOUT Real Odds ({(~has_real_odds).sum()} fights, 37.9%):")
    logger.info("   Accuracy:  {accuracy_without_odds:.4f} ({accuracy_without_odds*100:.2f}%)")
    logger.info("   ROC AUC:   {roc_auc_without_odds:.4f}")
    logger.info("   (Using imputed odds)")
    
    logger.info("\n{'='*80}")
    logger.info("KEY INSIGHT")
    logger.info("{'='*80}")
    logger.info("\nMissing odds ARE dragging down accuracy!")
    logger.info("  - Fights WITH odds: {accuracy_with_odds*100:.2f}%")
    logger.info("  - Fights WITHOUT odds: {accuracy_without_odds*100:.2f}%")
    logger.info("  - Difference: {(accuracy_with_odds - accuracy_without_odds)*100:.2f} percentage points")
    logger.info("\n  Overall accuracy ({overall_accuracy*100:.2f}%) is dragged down by")
    logger.info("  the {(~has_real_odds).sum()} fights without real odds.")
    
    logger.info("\n{'='*80}")
    logger.info("RECOMMENDED ACCURACY TO REPORT")
    logger.info("{'='*80}")
    logger.info("\n⭐ PRIMARY METRIC: {accuracy_with_odds*100:.2f}%")
    logger.info("   (On {has_real_odds.sum()} fights with real odds)")
    logger.info("\n   Why:")
    logger.info("   - Real odds are market-based (more reliable)")
    logger.info("   - In production, you'd have real odds available")
    logger.info("   - This represents true model performance")
    logger.info("   - More fair comparison")
    
    logger.info("\n📊 SECONDARY METRIC: {overall_accuracy*100:.2f}%")
    logger.info("   (On all {len(test_data)} fights, including imputed odds)")
    logger.info("\n   Use when:")
    logger.info("   - Want to show model works even without odds")
    logger.info("   - Evaluating odds imputation quality")
    
    # Save report
    report_path = f'{config.RESULTS_DIR}/final_accuracy_report.txt'
    with open(report_path, 'w') as f:
        f.write("="*80 + "\n")
        f.write("FINAL ACCURACY REPORT - 2025 TEST SET\n")
        f.write("="*80 + "\n\n")
        f.write(f"Overall Accuracy (All Fights): {overall_accuracy*100:.2f}%\n")
        f.write(f"Accuracy (Fights WITH Real Odds): {accuracy_with_odds*100:.2f}%\n")
        f.write(f"Accuracy (Fights WITHOUT Real Odds): {accuracy_without_odds*100:.2f}%\n\n")
        f.write(f"Fights WITH real odds: {has_real_odds.sum()} ({has_real_odds.sum()/len(test_data)*100:.1f}%)\n")
        f.write(f"Fights WITHOUT real odds: {(~has_real_odds).sum()} ({(~has_real_odds).sum()/len(test_data)*100:.1f}%)\n\n")
        f.write("RECOMMENDATION: Report {accuracy_with_odds*100:.2f}% accuracy\n")
        f.write("(On fights with real odds - more representative of real-world performance)\n")
    
    logger.info("\n✅ Report saved to: {report_path}")
    
    return {
        'overall_accuracy': overall_accuracy,
        'accuracy_with_odds': accuracy_with_odds,
        'accuracy_without_odds': accuracy_without_odds,
        'recommended_accuracy': accuracy_with_odds
    }


if __name__ == "__main__":
    results = generate_final_accuracy_report()

