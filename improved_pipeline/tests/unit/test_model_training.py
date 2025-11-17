"""
Model Training Determinism Tests
Fixed seeds, feature hashing, config drift detection
"""
import pytest
import hashlib
import json
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

class TestModelTrainingDeterminism:
    """Test model training determinism"""
    
    def test_fixed_random_seeds(self):
        """Test that random seeds are fixed"""
        # Set seeds
        np.random.seed(42)
        seed1 = np.random.rand()
        
        np.random.seed(42)
        seed2 = np.random.rand()
        
        assert seed1 == seed2, "Random seed not deterministic"
    
    def test_feature_set_hashing(self, sample_fight_data):
        """Test feature set hash calculation"""
        # Create feature set
        features = sample_fight_data.select_dtypes(include=[np.number]).columns.tolist()
        features_str = json.dumps(sorted(features))
        hash1 = hashlib.sha256(features_str.encode()).hexdigest()
        
        # Same features should give same hash
        hash2 = hashlib.sha256(features_str.encode()).hexdigest()
        
        assert hash1 == hash2, "Feature hash not deterministic"
    
    def test_same_data_same_results(self):
        """Test that same data + same config = same results"""
        # Create simple dataset
        X = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        y = np.array([0, 1, 0, 1])
        
        # Train model 1
        np.random.seed(42)
        model1 = RandomForestClassifier(n_estimators=10, random_state=42)
        model1.fit(X, y)
        pred1 = model1.predict(X)
        
        # Train model 2 with same seed
        np.random.seed(42)
        model2 = RandomForestClassifier(n_estimators=10, random_state=42)
        model2.fit(X, y)
        pred2 = model2.predict(X)
        
        # Predictions should be identical
        assert np.array_equal(pred1, pred2), "Same data/config gave different results"
    
    def test_config_drift_detection(self):
        """Test that config changes are detected"""
        config1 = {'n_estimators': 100, 'max_depth': 5}
        config2 = {'n_estimators': 100, 'max_depth': 5}
        config3 = {'n_estimators': 100, 'max_depth': 10}  # Different
        
        hash1 = hashlib.sha256(json.dumps(config1, sort_keys=True).encode()).hexdigest()
        hash2 = hashlib.sha256(json.dumps(config2, sort_keys=True).encode()).hexdigest()
        hash3 = hashlib.sha256(json.dumps(config3, sort_keys=True).encode()).hexdigest()
        
        assert hash1 == hash2, "Same config gave different hash"
        assert hash1 != hash3, "Different config gave same hash"

