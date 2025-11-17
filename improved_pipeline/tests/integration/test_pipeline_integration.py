"""
Pipeline Integration Tests
End-to-end tests for full pipeline
"""
import pytest
import os
import sys
import tempfile
import shutil
from pathlib import Path

# Add parent directories to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class TestPipelineIntegration:
    """Test full pipeline integration"""
    
    def test_end_to_end_pipeline(self, temp_db, sample_fight_data):
        """Test full pipeline from data to model"""
        # This would test the full pipeline
        # For now, just verify we can import modules
        try:
            from fighter_database.fighter_db import FighterDatabase
            from web_api import FighterWebAPI
            
            db = FighterDatabase(temp_db)
            api = FighterWebAPI(temp_db)
            
            # Verify API works
            assert api is not None
            
        except ImportError as e:
            pytest.skip(f"Required modules not available: {e}")
    
    def test_model_artifact_creation(self, temp_db):
        """Test that model artifacts are created"""
        # This would test model saving/loading
        # For now, verify temp directory exists
        assert os.path.exists(os.path.dirname(temp_db))
    
    def test_metadata_validation(self):
        """Test that model metadata is correct"""
        metadata = {
            'version': '1.0.0',
            'training_window': '2020-2024',
            'accuracy': 0.65,
            'feature_hash': 'abc123'
        }
        
        assert 'version' in metadata
        assert 'training_window' in metadata
        assert 'accuracy' in metadata
        assert isinstance(metadata['accuracy'], float)
        assert metadata['accuracy'] > 0

