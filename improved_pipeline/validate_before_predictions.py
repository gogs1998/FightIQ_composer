"""
VALIDATION SCRIPT - Run this before making predictions
Ensures all fighter stats are correctly extracted
"""
import sys
from utils.logger import get_logger
logger = get_logger(__name__)
from verify_fighter_stats_correct import verify_all_ufc_322_fights
from test_stat_extraction import test_stat_extraction

logger.info("="*80)
logger.info("PRE-PREDICTION VALIDATION")
logger.info("="*80)
logger.info("\nThis script verifies that fighter stats are correctly extracted")
logger.info("before making predictions. DO NOT SKIP THIS STEP.\n")

# Run verification
logger.info("\n1. Verifying all UFC 322 fights...")
verification_passed = verify_all_ufc_322_fights()

logger.info("\n2. Running unit tests...")
tests_passed = test_stat_extraction()

logger.info("\n" + "="*80)
logger.info("VALIDATION SUMMARY")
logger.info("="*80)

if verification_passed and tests_passed:
    logger.info("✅ ALL VALIDATIONS PASSED")
    logger.info("✅ Safe to proceed with predictions")
    sys.exit(0)
else:
    logger.info("❌ VALIDATION FAILED")
    logger.info("❌ DO NOT PROCEED WITH PREDICTIONS")
    logger.info("❌ Fix the stat extraction bug first")
    sys.exit(1)



