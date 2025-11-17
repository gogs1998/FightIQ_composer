"""
Safe Predictor - Main pipeline with validation at every stage
"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
from typing import List, Dict, Optional
import pickle
import os
import sys
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

from data_loader import DataLoader
from fighter_stats_extractor import FighterStatsExtractor, FighterStats
from fight_builder import FightBuilder
# Import existing preprocessor and model
from data_preprocessing import DataPreprocessor
from model_training import ModelTrainer

class SafePredictor:
    """
    Safe prediction pipeline with validation at every stage
    """
    
    def __init__(self):
        """Initialize predictor with all components"""
        logger.info("="*80)
        logger.info("INITIALIZING SAFE PREDICTOR")
        logger.info("="*80)
        
        # Stage 1: Load data
        self.data_loader = DataLoader()
        self.raw_data = self.data_loader.load()
        
        # Stage 2: Initialize extractor
        self.stats_extractor = FighterStatsExtractor(self.raw_data)
        
        # Stage 3: Initialize fight builder
        self.fight_builder = FightBuilder(self.raw_data)
        
        # Stage 4: Load preprocessor and model
        self._load_model_components()
        
        # Validation log
        self.validation_log = []
        self.validation_log.extend(self.data_loader.get_validation_log())
    
    def _load_model_components(self):
        """Load preprocessor and model with validation"""
        logger.info("\nLoading model components...")
        
        model_path = f'{config.RESULTS_DIR}/best_model_stacking.pkl'
        preprocessor_path = f'{config.RESULTS_DIR}/preprocessor.pkl'
        selector_path = f'{config.RESULTS_DIR}/feature_selector.pkl'
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found: {model_path}")
        if not os.path.exists(preprocessor_path):
            raise FileNotFoundError(f"Preprocessor not found: {preprocessor_path}")
        
        with open(model_path, 'rb') as f:
            self.model = pickle.load(f)
        
        with open(preprocessor_path, 'rb') as f:
            self.preprocessor = pickle.load(f)
        
        if os.path.exists(selector_path):
            with open(selector_path, 'rb') as f:
                self.feature_selector = pickle.load(f)
        else:
            self.feature_selector = None
        
        logger.info("  ✅ Model components loaded")
    
    def predict_fight(self, f1_name: str, f2_name: str,
                     event_date: str, event_name: str,
                     f1_odds: Optional[float] = None,
                     f2_odds: Optional[float] = None) -> Dict:
        """
        Predict a single fight with full validation
        
        Args:
            f1_name: Fighter 1 name
            f2_name: Fighter 2 name
            event_date: Event date (YYYY-MM-DD)
            event_name: Event name
            f1_odds: Optional odds for fighter 1
            f2_odds: Optional odds for fighter 2
            
        Returns:
            Dict with prediction results
        """
        logger.info("\n" + "="*80)
        logger.info("PREDICTING: {f1_name} vs {f2_name}")
        logger.info("="*80)
        
        # Stage 2: Extract fighter stats (with validation)
        f1_stats, f2_stats = self.stats_extractor.extract_fight_stats(f1_name, f2_name)
        
        # Stage 3: Build fight record (with validation)
        fight_record = self.fight_builder.build_fight(
            f1_stats, f2_stats, event_date, event_name, f1_odds, f2_odds
        )
        
        # Stage 4: Create features (with validation)
        features = self._create_features(fight_record)
        
        # Stage 5: Make prediction (with validation)
        prediction = self._make_prediction(features, f1_name, f2_name)
        
        # Stage 6: Validate prediction
        self._validate_prediction(prediction, f1_stats, f2_stats)
        
        return {
            'f1_name': f1_name,
            'f2_name': f2_name,
            'predicted_winner': f1_name if prediction['prediction'] == 1 else f2_name,
            'prob_f1_win': prediction['prob_f1_win'],
            'prob_f2_win': prediction['prob_f2_win'],
            'confidence': prediction['confidence'],
            'f1_stats': f1_stats,
            'f2_stats': f2_stats,
            'validation_log': self.validation_log.copy(),
        }
    
    def _create_features(self, fight_record: pd.Series) -> pd.DataFrame:
        """Create features from fight record with validation"""
        logger.info("\nCreating features...")
        
        # Add fight to dataset temporarily
        temp_data = pd.concat([self.raw_data, pd.DataFrame([fight_record])], ignore_index=True)
        self.preprocessor.raw_data = temp_data
        
        # Create features
        features_df, _ = self.preprocessor.prepare_features()
        fight_features = features_df.iloc[[-1]].drop(columns=['event_date'], errors='ignore')
        
        # Handle missing values
        fight_features = self.preprocessor.handle_missing_values(
            fight_features, fight_features, fight_features
        )[0]
        
        # Apply feature selection
        if self.feature_selector is not None:
            selected_features = fight_features.columns[self.feature_selector.get_support()].tolist()
            fight_features = fight_features[selected_features]
        
        # Validate features
        if fight_features.isna().any().any():
            raise ValueError("Features contain NaN values")
        
        if np.isinf(fight_features.values).any():
            raise ValueError("Features contain infinite values")
        
        logger.info("  ✅ Features created: {len(fight_features.columns)} features")
        
        return fight_features
    
    def _make_prediction(self, features: pd.DataFrame, f1_name: str, f2_name: str) -> Dict:
        """Make prediction with validation"""
        logger.info("\nMaking prediction...")
        
        # Validate feature count matches model
        if hasattr(self.model, 'n_features_in_'):
            if len(features.columns) != self.model.n_features_in_:
                raise ValueError(
                    f"Feature count mismatch: model expects {self.model.n_features_in_}, "
                    f"got {len(features.columns)}"
                )
        
        # Get prediction
        prob = self.model.predict_proba(features)[0]
        prediction = self.model.predict(features)[0]
        
        result = {
            'prediction': int(prediction),
            'prob_f1_win': float(prob[1]),
            'prob_f2_win': float(prob[0]),
            'confidence': float(max(prob)),
        }
        
        # Validate probabilities
        if abs(result['prob_f1_win'] + result['prob_f2_win'] - 1.0) > 0.01:
            raise ValueError(f"Probabilities don't sum to 1: {result['prob_f1_win']} + {result['prob_f2_win']}")
        
        logger.info("  ✅ Prediction: {f1_name if prediction == 1 else f2_name} ({result['confidence']:.1%})")
        
        return result
    
    def _validate_prediction(self, prediction: Dict, f1_stats: FighterStats, f2_stats: FighterStats):
        """Validate prediction makes sense given stats"""
        logger.info("\nValidating prediction...")
        
        # Check if prediction is reasonable
        # (e.g., if f1 has way better stats, prediction should favor f1)
        # This is a sanity check, not a hard requirement
        
        predicted_f1 = prediction['prediction'] == 1
        f1_advantage = f1_stats.win_pct - f2_stats.win_pct
        
        if abs(f1_advantage) > 0.2:  # Significant advantage
            if f1_advantage > 0 and not predicted_f1:
                logger.info("  ⚠️  Warning: f1 has {f1_advantage:.1%} better win %, but model predicts f2")
            elif f1_advantage < 0 and predicted_f1:
                logger.info("  ⚠️  Warning: f2 has {abs(f1_advantage):.1%} better win %, but model predicts f1")
        
        logger.info("  ✅ Prediction validated")
    
    def predict_fights(self, fights: List[Dict]) -> pd.DataFrame:
        """
        Predict multiple fights
        
        Args:
            fights: List of dicts with keys:
                - f_1_name: Fighter 1 name
                - f_2_name: Fighter 2 name
                - event_date: Event date
                - event_name: Event name
                - f_1_odds: Optional odds
                - f_2_odds: Optional odds
                
        Returns:
            DataFrame with predictions
        """
        predictions = []
        
        for i, fight in enumerate(fights, 1):
            try:
                pred = self.predict_fight(
                    fight['f_1_name'],
                    fight['f_2_name'],
                    fight['event_date'],
                    fight.get('event_name', 'UFC Event'),
                    fight.get('f_1_odds'),
                    fight.get('f_2_odds'),
                )
                predictions.append(pred)
            except Exception as e:
                logger.info("\n❌ ERROR predicting fight {i}: {e}")
                raise
        
        return pd.DataFrame(predictions)
    
    def get_validation_log(self) -> List[str]:
        """Get complete validation log"""
        log = self.validation_log.copy()
        log.extend(self.stats_extractor.get_validation_log())
        log.extend(self.fight_builder.get_validation_log())
        return log

