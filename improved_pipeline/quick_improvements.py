from utils.logger import get_logger
logger = get_logger(__name__)
"""
Quick improvements to push accuracy further
1. Probability calibration
2. Better meta-learner (XGBoost)
3. Polynomial features
"""

# These improvements are now integrated into:
# - model_training.py: Better meta-learner + probability calibration
# - data_preprocessing.py: Polynomial features

logger.info("Quick improvements integrated into pipeline:")
logger.info("1. ✅ XGBoost meta-learner (instead of Logistic Regression)")
logger.info("2. ✅ Probability calibration (isotonic)")
logger.info("3. ✅ Polynomial features (squared/cubed for top features)")

