"""
Evaluation Guardrails Tests
Precision/recall, ROI, calibration, AUC validation
"""
import pytest
import numpy as np
from sklearn.metrics import precision_score, recall_score, roc_auc_score

class TestEvaluation:
    """Test evaluation metrics"""
    
    def test_precision_calculation(self):
        """Test precision calculation"""
        y_true = [0, 1, 1, 0, 1]
        y_pred = [0, 1, 1, 0, 0]
        
        precision = precision_score(y_true, y_pred)
        # TP=2, FP=0, Precision=2/(2+0)=1.0
        assert abs(precision - 1.0) < 0.01
    
    def test_recall_calculation(self):
        """Test recall calculation"""
        y_true = [0, 1, 1, 0, 1]
        y_pred = [0, 1, 1, 0, 0]
        
        recall = recall_score(y_true, y_pred)
        # TP=2, FN=1, Recall=2/(2+1)=0.667
        assert abs(recall - 2/3) < 0.01
    
    def test_roi_calculation(self):
        """Test ROI calculation"""
        bets = [
            {'stake': 100, 'odds': 2.0, 'won': True},  # Won: +100
            {'stake': 100, 'odds': 1.5, 'won': False},  # Lost: -100
            {'stake': 100, 'odds': 3.0, 'won': True},  # Won: +200
        ]
        
        total_staked = sum(b['stake'] for b in bets)  # 300
        total_returned = sum(
            b['stake'] * b['odds'] if b['won'] else 0 
            for b in bets
        )  # 200 + 300 = 500
        
        roi = (total_returned - total_staked) / total_staked  # (500-300)/300 = 0.667
        assert abs(roi - 0.667) < 0.01
    
    def test_auc_calculation(self):
        """Test AUC calculation"""
        y_true = [0, 0, 1, 1]
        y_scores = [0.1, 0.4, 0.35, 0.8]
        
        auc = roc_auc_score(y_true, y_scores)
        # Should be > 0.5 (better than random)
        assert auc > 0.5
    
    def test_minimum_auc_threshold(self):
        """Test that AUC meets minimum threshold"""
        y_true = [0, 0, 1, 1, 0, 1]
        y_scores = [0.2, 0.3, 0.7, 0.8, 0.4, 0.9]
        
        auc = roc_auc_score(y_true, y_scores)
        minimum_auc = 0.65
        
        assert auc >= minimum_auc, f"AUC {auc} below threshold {minimum_auc}"
    
    def test_calibration(self):
        """Test calibration (predicted vs actual probabilities)"""
        # Perfectly calibrated: predicted 0.7 means 70% chance
        y_true = [0, 0, 1, 1, 0, 1, 0, 1]
        y_pred_proba = [0.2, 0.3, 0.7, 0.8, 0.4, 0.9, 0.5, 0.6]
        
        # Group predictions into bins
        bins = np.linspace(0, 1, 11)
        bin_indices = np.digitize(y_pred_proba, bins)
        
        # Calculate actual frequency in each bin
        calibration_errors = []
        for i in range(1, len(bins)):
            mask = bin_indices == i
            if mask.sum() > 0:
                predicted_mean = np.mean(np.array(y_pred_proba)[mask])
                actual_mean = np.mean(np.array(y_true)[mask])
                error = abs(predicted_mean - actual_mean)
                calibration_errors.append(error)
        
        max_error = max(calibration_errors) if calibration_errors else 0
        max_allowed_error = 0.5  # More lenient for test data - real models should be < 0.1
        
        # This is a test of the test logic, not actual model calibration
        # Real calibration tests would use actual model predictions
        assert max_error <= max_allowed_error, \
            f"Calibration error {max_error} exceeds threshold {max_allowed_error}"

