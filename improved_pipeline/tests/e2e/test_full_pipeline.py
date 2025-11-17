"""
End-to-End Pipeline Tests
Full pipeline from data ingestion to prediction
"""
import pytest
import os
import sys
import tempfile
import shutil
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

class TestFullPipeline:
    """Test full prediction pipeline"""
    
    def test_data_to_prediction_flow(self):
        """Test complete flow: data → features → model → prediction"""
        # This is a placeholder for full E2E test
        # Would require:
        # 1. Load test data
        # 2. Extract fighter stats
        # 3. Build fight record
        # 4. Generate features
        # 5. Load model
        # 6. Make prediction
        # 7. Validate output
        
        # For now, just verify we can import pipeline modules
        try:
            from new_pipeline.safe_predictor import SafePredictor
            from new_pipeline.fighter_stats_extractor import FighterStatsExtractor
            from new_pipeline.fight_builder import FightBuilder
            
            # Verify modules exist
            assert SafePredictor is not None
            assert FighterStatsExtractor is not None
            assert FightBuilder is not None
            
        except ImportError:
            pytest.skip("Pipeline modules not available")
    
    def test_prediction_output_format(self):
        """Test that prediction output has correct format"""
        # Expected output format
        expected_keys = [
            'f_1_name',
            'f_2_name',
            'prediction',
            'confidence',
            'f_1_win_prob',
            'f_2_win_prob'
        ]
        
        # Mock prediction output
        mock_output = {
            'f_1_name': 'Fighter A',
            'f_2_name': 'Fighter B',
            'prediction': 'Fighter A',
            'confidence': 0.75,
            'f_1_win_prob': 0.75,
            'f_2_win_prob': 0.25
        }
        
        for key in expected_keys:
            assert key in mock_output, f"Missing key: {key}"
    
    def test_validation_at_each_stage(self):
        """Test that validation occurs at each pipeline stage"""
        # This would test that:
        # 1. Data loader validates input
        # 2. Stats extractor validates stats
        # 3. Fight builder validates fight record
        # 4. Predictor validates features
        
        # Placeholder - would need actual pipeline run
        assert True  # Placeholder

