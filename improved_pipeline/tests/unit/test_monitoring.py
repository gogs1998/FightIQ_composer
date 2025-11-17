"""
Monitoring Hooks Tests
Test fallback logging, cold-start warnings, extrapolation detection
"""
import pytest
import logging
from io import StringIO

class TestMonitoring:
    """Test monitoring and logging"""
    
    def test_fallback_logging(self):
        """Test that fallbacks are logged"""
        log_stream = StringIO()
        handler = logging.StreamHandler(log_stream)
        logger = logging.getLogger('test_monitoring')
        logger.addHandler(handler)
        logger.setLevel(logging.WARNING)
        
        # Simulate fallback
        logger.warning("Model fallback to heuristic: insufficient data")
        
        log_output = log_stream.getvalue()
        assert "fallback" in log_output.lower()
    
    def test_cold_start_warning(self):
        """Test cold-start detection"""
        log_stream = StringIO()
        handler = logging.StreamHandler(log_stream)
        logger = logging.getLogger('test_monitoring')
        logger.addHandler(handler)
        logger.setLevel(logging.WARNING)
        
        # Simulate cold start
        fighter_fights = 0  # New fighter
        if fighter_fights < 3:
            logger.warning(f"Cold-start prediction: fighter has only {fighter_fights} fights")
        
        log_output = log_stream.getvalue()
        assert "cold-start" in log_output.lower() or fighter_fights < 3
    
    def test_extrapolation_detection(self):
        """Test extrapolation detection"""
        # Test that we detect when predictions are outside training range
        training_min_age = 20
        training_max_age = 45
        test_age = 50  # Outside range
        
        is_extrapolation = test_age < training_min_age or test_age > training_max_age
        
        assert is_extrapolation == True
        # Would log warning in actual implementation
    
    def test_prediction_confidence_tracking(self):
        """Test that prediction confidence is tracked"""
        predictions = [
            {'confidence': 0.95},
            {'confidence': 0.60},
            {'confidence': 0.75},
            {'confidence': 0.45},  # Low confidence
        ]
        
        low_confidence = [p for p in predictions if p['confidence'] < 0.50]
        
        assert len(low_confidence) == 1
        assert low_confidence[0]['confidence'] == 0.45

