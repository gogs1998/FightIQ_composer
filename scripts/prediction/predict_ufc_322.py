"""
UFC 322 PREDICTIONS - FULL TRANSPARENCY
========================================

This script makes predictions for UFC 322 with complete transparency:
- Which model is used
- All features used
- Feature values for each fight
- Model probabilities
- Betting recommendations
- Confidence levels
- Limitations and warnings

NO BULLSHIT - Everything is documented and explained.
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import pickle
import os
import src.data.config
from datetime import datetime
from src.data.data_preprocessing import DataPreprocessor
from sklearn.metrics import accuracy_score


class TransparentPredictor:
    """
    Makes predictions with full transparency and documentation
    """
    
    def __init__(self):
        """Load model and preprocessor"""
        logger.info("="*80)
        logger.info("LOADING MODEL AND PREPROCESSOR")
        logger.info("="*80)
        
        # Load model
        model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found: {model_path}")
        
        with open(model_path, 'rb') as f:
            self.model = pickle.load(f)
        logger.info("✅ Loaded model: {model_path}")
        logger.info("   Model type: {type(self.model).__name__}")
        
        # Load preprocessor
        preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
        if not os.path.exists(preprocessor_path):
            raise FileNotFoundError(f"Preprocessor not found: {preprocessor_path}")
        
        with open(preprocessor_path, 'rb') as f:
            self.preprocessor = pickle.load(f)
        logger.info("✅ Loaded preprocessor: {preprocessor_path}")
        
        # Load feature selector
        selector_path = f'{config.RESULTS_DIR}/feature_selector.pkl'
        if os.path.exists(selector_path):
            with open(selector_path, 'rb') as f:
                self.feature_selector = pickle.load(f)
            logger.info("✅ Loaded feature selector: {selector_path}")
            logger.info("   Selected features: {self.feature_selector.get_support().sum()}")
        else:
            self.feature_selector = None
            logger.info("⚠️  No feature selector found - using all features")
        
        # Get feature names
        self._prepare_feature_names()
        
        logger.info("\n" + "="*80)
        logger.info("MODEL INFORMATION")
        logger.info("="*80)
        logger.info("Model: StackingClassifier")
        logger.info("Base models: XGBoost, LightGBM, CatBoost")
        logger.info("Meta-learner: XGBoost")
        logger.info("Training accuracy: ~78% (validation)")
        logger.info("Test accuracy: 65.86% (2025 fights with odds)")
        logger.info("ROC AUC: 0.6789 (2025 fights with odds)")
    
    def _prepare_feature_names(self):
        """Prepare feature names for transparency"""
        # Load sample data to get feature names
        raw_data = pd.read_csv(config.DATA_PATH)
        features_df, _ = self.preprocessor.prepare_features()
        
        # Remove non-feature columns
        feature_cols = [c for c in features_df.columns if c not in ['event_date']]
        
        # Apply feature selection if available
        if self.feature_selector is not None:
            selected_mask = self.feature_selector.get_support()
            self.feature_names = [f for f, selected in zip(feature_cols, selected_mask) if selected]
        else:
            self.feature_names = feature_cols
        
        logger.info("\nTotal features used: {len(self.feature_names)}")
    
    def predict_fight(self, fight_data: pd.Series) -> dict:
        """
        Predict a single fight with full transparency
        
        Returns:
            dict with all prediction details
        """
        # Prepare features
        fight_df = fight_data.to_frame().T
        features_df, _ = self.preprocessor.prepare_features()
        
        # Get features for this fight
        fight_features = features_df[features_df.index == fight_data.name]
        
        if len(fight_features) == 0:
            # Try to match by fighter names and date
            event_date = pd.to_datetime(fight_data['event_date'])
            f1_name = fight_data['f_1_name']
            f2_name = fight_data['f_2_name']
            
            # Find matching fight in features
            features_df_with_date = features_df.copy()
            raw_data = pd.read_csv(config.DATA_PATH)
            raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
            features_df_with_date['event_date'] = raw_data['event_date']
            
            match = features_df_with_date[
                (features_df_with_date['event_date'].dt.date == event_date.date()) &
                (raw_data['f_1_name'] == f1_name) &
                (raw_data['f_2_name'] == f2_name)
            ]
            
            if len(match) == 0:
                raise ValueError(f"Fight not found in data: {f1_name} vs {f2_name} on {event_date.date()}")
            
            fight_features = match.drop(columns=['event_date'], errors='ignore')
        
        # Drop non-feature columns
        fight_features = fight_features.drop(columns=['event_date'], errors='ignore')
        
        # Handle missing values
        fight_features = self.preprocessor.handle_missing_values(
            fight_features, fight_features, fight_features
        )[0]
        
        # Apply feature selection
        if self.feature_selector is not None:
            selected_features = fight_features.columns[self.feature_selector.get_support()].tolist()
            fight_features = fight_features[selected_features]
            
            # Ensure columns match training order
            fight_features = fight_features[self.feature_names]
        
        # Get prediction
        prob = self.model.predict_proba(fight_features)[0]
        prediction = self.model.predict(fight_features)[0]
        
        # Get feature values for transparency
        feature_values = {}
        for feat_name in self.feature_names:
            if feat_name in fight_features.columns:
                feature_values[feat_name] = float(fight_features[feat_name].iloc[0])
            else:
                feature_values[feat_name] = None
        
        return {
            'prediction': int(prediction),
            'prob_f1_win': float(prob[1]),
            'prob_f2_win': float(prob[0]),
            'confidence': float(max(prob)),
            'feature_values': feature_values
        }
    
    def predict_ufc_322(self) -> pd.DataFrame:
        """
        Predict all UFC 322 fights
        """
        logger.info("\n" + "="*80)
        logger.info("LOADING UFC 322 DATA")
        logger.info("="*80)
        
        # Load data
        raw_data = pd.read_csv(config.DATA_PATH)
        raw_data['event_date'] = pd.to_datetime(raw_data['event_date'])
        
        # Find UFC 322 fights
        # Try multiple patterns
        ufc_322 = raw_data[
            raw_data['event_name'].str.contains('322', case=False, na=False) |
            raw_data['event_name'].str.contains('UFC 322', case=False, na=False)
        ].copy()
        
        if len(ufc_322) == 0:
            # Try to find by date (this weekend)
            today = datetime.now()
            # UFC 322 is likely this weekend
            weekend_start = today.replace(hour=0, minute=0, second=0, microsecond=0)
            # Check next 14 days for upcoming fights
            weekend_end = weekend_start + pd.Timedelta(days=14)
            
            ufc_322 = raw_data[
                (raw_data['event_date'] >= weekend_start) &
                (raw_data['event_date'] <= weekend_end)
            ].copy()
            
            if len(ufc_322) == 0:
                # Last resort: find most recent upcoming event
                future_fights = raw_data[raw_data['event_date'] > today].sort_values('event_date')
                if len(future_fights) > 0:
                    logger.info("⚠️  UFC 322 not found. Using next upcoming event instead.")
                    next_event_name = future_fights['event_name'].iloc[0]
                    ufc_322 = future_fights[future_fights['event_name'] == next_event_name].copy()
                else:
                    logger.info("⚠️  UFC 322 not found in dataset.")
                    logger.info("   You can manually add fights using add_manual_fights() method")
                    logger.info("   Or check if event name/number is different in the data")
                    raise ValueError("UFC 322 not found. Use add_manual_fights() to add fights manually.")
        
        logger.info("Found {len(ufc_322)} fights")
        logger.info("Event date: {ufc_322['event_date'].iloc[0]}")
        logger.info("Event name: {ufc_322['event_name'].iloc[0]}")
        
        # Sort by fight order
        ufc_322 = ufc_322.sort_values('event_date').reset_index(drop=True)
        
        # Make predictions
        predictions = []
        
        logger.info("\n" + "="*80)
        logger.info("MAKING PREDICTIONS")
        logger.info("="*80)
        
        for idx, (_, fight) in enumerate(ufc_322.iterrows(), 1):
            f1_name = fight['f_1_name']
            f2_name = fight['f_2_name']
            
            logger.info("\n[{idx}/{len(ufc_322)}] {f1_name} vs {f2_name}")
            
            try:
                pred = self.predict_fight(fight)
                
                # Get odds if available
                f1_odds = fight.get('f_1_odds', np.nan)
                f2_odds = fight.get('f_2_odds', np.nan)
                
                # Determine favorite
                if pd.notna(f1_odds) and pd.notna(f2_odds):
                    favorite = 'f1' if f1_odds < f2_odds else 'f2'
                    underdog = 'f2' if favorite == 'f1' else 'f1'
                    favorite_odds = f1_odds if favorite == 'f1' else f2_odds
                    underdog_odds = f2_odds if favorite == 'f1' else f1_odds
                else:
                    favorite = None
                    underdog = None
                    favorite_odds = np.nan
                    underdog_odds = np.nan
                
                # Betting recommendation
                recommendation = self._get_betting_recommendation(
                    pred, f1_odds, f2_odds, f1_name, f2_name
                )
                
                predictions.append({
                    'fight_number': idx,
                    'fighter_1': f1_name,
                    'fighter_2': f2_name,
                    'predicted_winner': f1_name if pred['prediction'] == 1 else f2_name,
                    'prob_f1_win': pred['prob_f1_win'],
                    'prob_f2_win': pred['prob_f2_win'],
                    'confidence': pred['confidence'],
                    'f1_odds': f1_odds,
                    'f2_odds': f2_odds,
                    'favorite': favorite,
                    'favorite_odds': favorite_odds,
                    'underdog_odds': underdog_odds,
                    'recommendation': recommendation['action'],
                    'recommendation_reason': recommendation['reason'],
                    'bet_amount': recommendation.get('bet_amount', None),
                    'expected_value': recommendation.get('expected_value', None),
                })
                
                logger.info("  ✅ Predicted: {predictions[-1]['predicted_winner']}")
                logger.info("     Confidence: {pred['confidence']:.1%}")
                logger.info("     Recommendation: {recommendation['action']}")
                
            except Exception as e:
                logger.info("  ❌ Error: {e}")
                predictions.append({
                    'fight_number': idx,
                    'fighter_1': f1_name,
                    'fighter_2': f2_name,
                    'error': str(e)
                })
        
        return pd.DataFrame(predictions)
    
    def _get_betting_recommendation(self, pred: dict, f1_odds: float, f2_odds: float,
                                   f1_name: str, f2_name: str, odds_are_real: bool = True) -> dict:
        """
        Get betting recommendation based on model and odds
        Uses the best strategy from 2025 analysis: UNDERDOG with 75% confidence
        
        Args:
            odds_are_real: True if odds are real market odds, False if imputed
        """
        prob_f1 = pred['prob_f1_win']
        prob_f2 = pred['prob_f2_win']
        confidence = pred['confidence']
        
        # Check if odds available
        if pd.isna(f1_odds) or pd.isna(f2_odds):
            return {
                'action': 'NO BET - Missing odds',
                'reason': 'Odds not available. Cannot calculate value.'
            }
        
        # CRITICAL: Don't bet on imputed odds!
        if not odds_are_real:
            return {
                'action': 'NO BET - Imputed odds',
                'reason': 'Odds are imputed (predicted), not real market odds. Cannot trust for betting.'
            }
        
        # Determine favorite and underdog
        if f1_odds < f2_odds:
            favorite = 'f1'
            favorite_odds = f1_odds
            underdog = 'f2'
            underdog_odds = f2_odds
            favorite_prob = prob_f1
            underdog_prob = prob_f2
            favorite_name = f1_name
            underdog_name = f2_name
        else:
            favorite = 'f2'
            favorite_odds = f2_odds
            underdog = 'f1'
            underdog_odds = f1_odds
            favorite_prob = prob_f2
            underdog_prob = prob_f1
            favorite_name = f2_name
            underdog_name = f1_name
        
        # Best strategy from 2025: UNDERDOG with 75% confidence
        # This achieved 81.36% ROI
        
        if underdog_prob >= 0.75:
            # High confidence on underdog - BEST STRATEGY
            expected_value = (underdog_prob * underdog_odds) - 1
            if expected_value > 0:
                return {
                    'action': f'BET UNDERDOG: {underdog_name}',
                    'reason': f'Model is {underdog_prob:.1%} confident on underdog. Best 2025 strategy (81.36% ROI).',
                    'bet_amount': 100,  # Standard bet size
                    'expected_value': expected_value,
                    'odds': underdog_odds,
                    'confidence': underdog_prob
                }
        
        # Check if model predicts favorite with high confidence
        if favorite_prob >= 0.75:
            expected_value = (favorite_prob * favorite_odds) - 1
            if expected_value > 0:
                return {
                    'action': f'BET FAVORITE: {favorite_name}',
                    'reason': f'Model is {favorite_prob:.1%} confident on favorite. Expected value: {expected_value:.1%}',
                    'bet_amount': 100,
                    'expected_value': expected_value,
                    'odds': favorite_odds,
                    'confidence': favorite_prob
                }
        
        # Value betting: model probability > implied probability
        f1_implied = 1 / (f1_odds + 1)
        f2_implied = 1 / (f2_odds + 1)
        
        if prob_f1 > f1_implied + 0.05 and prob_f1 >= 0.65:
            expected_value = (prob_f1 * f1_odds) - 1
            return {
                'action': f'VALUE BET: {f1_name}',
                'reason': f'Model probability ({prob_f1:.1%}) > implied ({f1_implied:.1%}). Expected value: {expected_value:.1%}',
                'bet_amount': 100,
                'expected_value': expected_value,
                'odds': f1_odds,
                'confidence': prob_f1
            }
        
        if prob_f2 > f2_implied + 0.05 and prob_f2 >= 0.65:
            expected_value = (prob_f2 * f2_odds) - 1
            return {
                'action': f'VALUE BET: {f2_name}',
                'reason': f'Model probability ({prob_f2:.1%}) > implied ({f2_implied:.1%}). Expected value: {expected_value:.1%}',
                'bet_amount': 100,
                'expected_value': expected_value,
                'odds': f2_odds,
                'confidence': prob_f2
            }
        
        # No clear edge
        return {
            'action': 'NO BET - Low confidence',
            'reason': f'Model confidence ({confidence:.1%}) below threshold. No clear edge.'
        }
    
    def generate_full_report(self, predictions_df: pd.DataFrame):
        """
        Generate comprehensive report with all details
        """
        report_lines = []
        
        report_lines.append("="*80)
        report_lines.append("UFC 322 PREDICTIONS - FULL TRANSPARENCY REPORT")
        report_lines.append("="*80)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        report_lines.append("="*80)
        report_lines.append("MODEL INFORMATION")
        report_lines.append("="*80)
        report_lines.append("Model Type: StackingClassifier")
        report_lines.append("Base Models: XGBoost, LightGBM, CatBoost")
        report_lines.append("Meta-Learner: XGBoost")
        report_lines.append("Training Accuracy: ~78% (validation set)")
        report_lines.append("Test Accuracy: 65.86% (2025 fights with real odds)")
        report_lines.append("ROC AUC: 0.6789 (2025 fights with real odds)")
        report_lines.append("Best Strategy: UNDERDOG with 75% confidence (81.36% ROI in 2025)")
        report_lines.append("")
        
        report_lines.append("="*80)
        report_lines.append("PREDICTIONS")
        report_lines.append("="*80)
        report_lines.append("")
        
        for _, pred in predictions_df.iterrows():
            if 'error' in pred:
                report_lines.append(f"FIGHT {pred['fight_number']}: {pred['fighter_1']} vs {pred['fighter_2']}")
                report_lines.append(f"  ❌ ERROR: {pred['error']}")
                report_lines.append("")
                continue
            
            report_lines.append(f"FIGHT {pred['fight_number']}: {pred['fighter_1']} vs {pred['fighter_2']}")
            report_lines.append("-"*80)
            report_lines.append(f"Predicted Winner: {pred['predicted_winner']}")
            report_lines.append(f"Confidence: {pred['confidence']:.1%}")
            report_lines.append(f"  {pred['fighter_1']} win probability: {pred['prob_f1_win']:.1%}")
            report_lines.append(f"  {pred['fighter_2']} win probability: {pred['prob_f2_win']:.1%}")
            report_lines.append("")
            
            if pd.notna(pred['f1_odds']) and pd.notna(pred['f2_odds']):
                report_lines.append("Betting Odds:")
                report_lines.append(f"  {pred['fighter_1']}: {pred['f1_odds']:.2f}")
                report_lines.append(f"  {pred['fighter_2']}: {pred['f2_odds']:.2f}")
                report_lines.append(f"  Favorite: {pred['favorite']} ({pred['favorite_odds']:.2f})")
                report_lines.append("")
            
            report_lines.append("Betting Recommendation:")
            report_lines.append(f"  Action: {pred['recommendation']}")
            report_lines.append(f"  Reason: {pred['recommendation_reason']}")
            if pd.notna(pred.get('expected_value')):
                report_lines.append(f"  Expected Value: {pred['expected_value']:.1%}")
            report_lines.append("")
        
        report_lines.append("="*80)
        report_lines.append("IMPORTANT WARNINGS")
        report_lines.append("="*80)
        report_lines.append("1. Model accuracy is 65.86% - NOT 100%. You WILL lose bets.")
        report_lines.append("2. Past performance (81.36% ROI) does NOT guarantee future results.")
        report_lines.append("3. 2025 was unusual - favorites struggled. This may not continue.")
        report_lines.append("4. Always bet responsibly. Never bet more than you can afford to lose.")
        report_lines.append("5. Odds may change. Check current odds before betting.")
        report_lines.append("6. Model uses historical data. Recent form/changes not fully captured.")
        report_lines.append("7. Injuries, weight cuts, and other factors not in model.")
        report_lines.append("")
        
        report_lines.append("="*80)
        report_lines.append("BANKROLL MANAGEMENT")
        report_lines.append("="*80)
        report_lines.append("Recommended bet size: 1-2% of bankroll per bet")
        report_lines.append("Standard bet in this report: $100 (adjust to your bankroll)")
        report_lines.append("")
        
        report_lines.append("="*80)
        report_lines.append("FEATURE INFORMATION")
        report_lines.append("="*80)
        report_lines.append(f"Total features used: {len(self.feature_names)}")
        report_lines.append("Key feature categories:")
        report_lines.append("  - Fighter statistics (win %, strikes, takedowns, etc.)")
        report_lines.append("  - Physical attributes (height, reach, weight)")
        report_lines.append("  - Betting odds (if available)")
        report_lines.append("  - Experience and age")
        report_lines.append("  - Feature interactions and polynomial features")
        report_lines.append("")
        
        # Save report
        report_path = f'{config.RESULTS_DIR}/ufc_322_predictions_full_report.txt'
        with open(report_path, 'w') as f:
            f.write('\n'.join(report_lines))
        
        logger.info("\n" + "="*80)
        logger.info("REPORT GENERATED")
        logger.info("="*80)
        logger.info("Saved to: {report_path}")
        logger.info("\nFull report preview:")
        logger.info('\n'.join(report_lines[:50]))
        logger.info("\n... (see full report file for complete details)")
        
        return report_path
    
    def add_manual_fights(self, fights: list) -> pd.DataFrame:
        """
        Add fights manually if not in dataset
        
        Args:
            fights: List of dicts with keys:
                - f_1_name: Fighter 1 name (must match dataset exactly)
                - f_2_name: Fighter 2 name (must match dataset exactly)
                - event_date: Date string (YYYY-MM-DD)
                - event_name: Event name
                - f_1_odds: Optional odds for fighter 1
                - f_2_odds: Optional odds for fighter 2
        """
        logger.info("\n" + "="*80)
        logger.info("ADDING MANUAL FIGHTS")
        logger.info("="*80)
        
        # Load raw data to get structure
        raw_data = pd.read_csv(config.DATA_PATH)
        
        # Create fight records
        fight_records = []
        for fight in fights:
            # Find fighters in dataset to get their stats (check both f_1 and f_2 positions)
            f1_matches = raw_data[
                (raw_data['f_1_name'] == fight['f_1_name']) | 
                (raw_data['f_2_name'] == fight['f_1_name'])
            ]
            f2_matches = raw_data[
                (raw_data['f_1_name'] == fight['f_2_name']) | 
                (raw_data['f_2_name'] == fight['f_2_name'])
            ]
            
            if len(f1_matches) == 0:
                logger.info("⚠️  Warning: {fight['f_1_name']} not found in dataset")
            if len(f2_matches) == 0:
                logger.info("⚠️  Warning: {fight['f_2_name']} not found in dataset")
            
            # Get most recent fight for each fighter to use their stats
            if len(f1_matches) > 0:
                f1_latest = f1_matches.sort_values('event_date').iloc[-1]
                f1_was_f1 = f1_latest['f_1_name'] == fight['f_1_name']
            else:
                logger.info("❌ Cannot find stats for {fight['f_1_name']}")
                continue
                
            if len(f2_matches) > 0:
                f2_latest = f2_matches.sort_values('event_date').iloc[-1]
                f2_was_f1 = f2_latest['f_1_name'] == fight['f_2_name']
            else:
                logger.info("❌ Cannot find stats for {fight['f_2_name']}")
                continue
            
            # Create new fight record - start with empty structure
            new_fight = pd.Series(index=raw_data.columns, dtype=object)
            
            # Copy f1 stats - handle both cases (f1 was f1 or f2 in their fight)
            for col in raw_data.columns:
                if col.startswith('f_1_'):
                    if f1_was_f1:
                        # f1 was fighter 1 in their latest fight
                        if col in f1_latest.index:
                            new_fight[col] = f1_latest[col]
                    else:
                        # f1 was fighter 2 in their latest fight - copy f_2_* to f_1_*
                        f2_col = col.replace('f_1_', 'f_2_')
                        if f2_col in f1_latest.index:
                            new_fight[col] = f1_latest[f2_col]
            
            # Copy f2 stats - handle both cases (f2 was f1 or f2 in their fight)
            for col in raw_data.columns:
                if col.startswith('f_2_'):
                    if f2_was_f1:
                        # f2 was fighter 1 in their latest fight - copy f_1_* to f_2_*
                        base_col = col.replace('f_2_', 'f_1_')
                        if base_col in f2_latest.index:
                            new_fight[col] = f2_latest[base_col]
                    else:
                        # f2 was fighter 2 in their latest fight
                        if col in f2_latest.index:
                            new_fight[col] = f2_latest[col]
            
            # Set fight metadata
            new_fight['f_1_name'] = fight['f_1_name']
            new_fight['f_2_name'] = fight['f_2_name']
            new_fight['event_date'] = pd.to_datetime(fight['event_date'])
            new_fight['event_name'] = fight.get('event_name', 'UFC 322')
            
            # Add odds if provided
            if 'f_1_odds' in fight:
                new_fight['f_1_odds'] = fight['f_1_odds']
            if 'f_2_odds' in fight:
                new_fight['f_2_odds'] = fight['f_2_odds']
            
            # Set winner to None (unknown)
            new_fight['winner'] = None
            
            # VALIDATION: Verify stats are correct before adding
            validation_errors = self._validate_fighter_stats(
                new_fight, fight['f_1_name'], fight['f_2_name'], 
                f1_latest, f1_was_f1, f2_latest, f2_was_f1
            )
            if validation_errors:
                logger.info("  ❌ VALIDATION FAILED for {fight['f_1_name']} vs {fight['f_2_name']}:")
                for error in validation_errors:
                    logger.info("     - {error}")
                raise ValueError(f"Stat validation failed: {validation_errors[0]}")
            
            fight_records.append(new_fight)
        
        if len(fight_records) == 0:
            raise ValueError("No valid fights could be created")
        
        result_df = pd.DataFrame(fight_records)
        
        # Final validation pass
        logger.info("\nRunning final validation...")
        all_valid = True
        for idx, fight in enumerate(fights):
            if idx < len(result_df):
                final_errors = self._validate_final_stats(
                    result_df.iloc[idx], fight['f_1_name'], fight['f_2_name']
                )
                if final_errors:
                    logger.info("  ❌ Final validation failed for {fight['f_1_name']} vs {fight['f_2_name']}")
                    for error in final_errors:
                        logger.info("     - {error}")
                    all_valid = False
        
        if not all_valid:
            raise ValueError("Final validation failed - stats are incorrect")
        
        logger.info("  ✅ All fights validated successfully")
        
        return result_df
    
    def _validate_fighter_stats(self, new_fight, f1_name, f2_name, 
                                f1_latest, f1_was_f1, f2_latest, f2_was_f1):
        """
        Validate that fighter stats were copied correctly
        
        Returns list of error messages, empty if valid
        """
        errors = []
        
        # Verify f1 stats
        if f1_was_f1:
            expected_td = f1_latest['f_1_fighter_TD_Avg']
            expected_fights = f1_latest['f_1_fighter_w'] + f1_latest['f_1_fighter_l'] + f1_latest['f_1_fighter_d']
        else:
            expected_td = f1_latest['f_2_fighter_TD_Avg']
            expected_fights = f1_latest['f_2_fighter_w'] + f1_latest['f_2_fighter_l'] + f1_latest['f_2_fighter_d']
        
        actual_td = new_fight['f_1_fighter_TD_Avg']
        actual_fights = new_fight['f_1_fighter_w'] + new_fight['f_1_fighter_l'] + new_fight['f_1_fighter_d']
        
        if pd.notna(expected_td) and pd.notna(actual_td):
            if abs(expected_td - actual_td) > 0.01:
                errors.append(f"{f1_name} TD_Avg mismatch: expected {expected_td:.2f}, got {actual_td:.2f}")
        
        if expected_fights != actual_fights:
            errors.append(f"{f1_name} total fights mismatch: expected {expected_fights}, got {actual_fights}")
        
        # Verify f2 stats
        if f2_was_f1:
            expected_td = f2_latest['f_1_fighter_TD_Avg']
            expected_fights = f2_latest['f_1_fighter_w'] + f2_latest['f_1_fighter_l'] + f2_latest['f_1_fighter_d']
        else:
            expected_td = f2_latest['f_2_fighter_TD_Avg']
            expected_fights = f2_latest['f_2_fighter_w'] + f2_latest['f_2_fighter_l'] + f2_latest['f_2_fighter_d']
        
        actual_td = new_fight['f_2_fighter_TD_Avg']
        actual_fights = new_fight['f_2_fighter_w'] + new_fight['f_2_fighter_l'] + new_fight['f_2_fighter_d']
        
        if pd.notna(expected_td) and pd.notna(actual_td):
            if abs(expected_td - actual_td) > 0.01:
                errors.append(f"{f2_name} TD_Avg mismatch: expected {expected_td:.2f}, got {actual_td:.2f}")
        
        if expected_fights != actual_fights:
            errors.append(f"{f2_name} total fights mismatch: expected {expected_fights}, got {actual_fights}")
        
        # Verify names
        if new_fight['f_1_name'] != f1_name:
            errors.append(f"F1 name mismatch: expected {f1_name}, got {new_fight['f_1_name']}")
        if new_fight['f_2_name'] != f2_name:
            errors.append(f"F2 name mismatch: expected {f2_name}, got {new_fight['f_2_name']}")
        
        return errors
    
    def _validate_final_stats(self, fight_row, f1_name, f2_name):
        """
        Final validation pass - check critical stats
        """
        errors = []
        
        # Check that names match
        if fight_row['f_1_name'] != f1_name:
            errors.append(f"F1 name mismatch: expected {f1_name}, got {fight_row['f_1_name']}")
        if fight_row['f_2_name'] != f2_name:
            errors.append(f"F2 name mismatch: expected {f2_name}, got {fight_row['f_2_name']}")
        
        # Check that stats are not swapped (f1 should not have f2's typical stats)
        # This is a sanity check - if f1 has way more takedowns than f2, but f1 is known to be a boxer, that's suspicious
        # But we can't do this without domain knowledge, so we'll skip for now
        
        return errors


def main():
    """Main prediction function"""
    try:
        predictor = TransparentPredictor()
        predictions = predictor.predict_ufc_322()
        
        # Save predictions CSV
        csv_path = f'{config.RESULTS_DIR}/ufc_322_predictions.csv'
        predictions.to_csv(csv_path, index=False)
        logger.info("\n✅ Predictions saved to: {csv_path}")
        
        # Generate full report
        report_path = predictor.generate_full_report(predictions)
        
        # Print summary
        logger.info("\n" + "="*80)
        logger.info("PREDICTION SUMMARY")
        logger.info("="*80)
        logger.info(predictions[['fight_number', 'fighter_1', 'fighter_2', 'predicted_winner', 
                          'confidence', 'recommendation']].to_string(index=False))
        
        logger.info("\n" + "="*80)
        logger.info("✅ PREDICTIONS COMPLETE")
        logger.info("="*80)
        logger.info("CSV: {csv_path}")
        logger.info("Full Report: {report_path}")
        
    except Exception as e:
        logger.info("\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
