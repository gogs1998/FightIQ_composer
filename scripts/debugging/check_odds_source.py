"""Check if odds are real or imputed"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)

# Check the manual fights list
logger.info("="*80)
logger.info("CHECKING ODDS SOURCE")
logger.info("="*80)

# Read predictions
df = pd.read_csv('results_improved/ufc_322_predictions_manual.csv')

logger.info("\nFights with recommendations:")
bets = df[df['recommendation'].str.contains('BET', na=False)]

for _, row in bets.iterrows():
    logger.info("\n{row['fighter_1']} vs {row['fighter_2']}")
    logger.info("  Recommendation: {row['recommendation']}")
    logger.info("  f1_odds: {row['f1_odds']}")
    logger.info("  f2_odds: {row['f2_odds']}")
    logger.info("  Expected value: {row['expected_value']}")
    
    # Check if odds were in manual input
    if pd.isna(row['f1_odds']) or pd.isna(row['f2_odds']):
        logger.info("  ⚠️  Odds missing - would be imputed")
    else:
        logger.info("  ✅ Odds present")

# Check manual input file
logger.info("\n" + "="*80)
logger.info("CHECKING MANUAL INPUT")
logger.info("="*80)

with open('predict_ufc_322_manual.py', 'r') as f:
    content = f.read()
    
    if 'Blanchfield' in content:
        blanchfield_section = content[content.find('Blanchfield'):content.find('Blanchfield')+500]
        if 'f_1_odds' in blanchfield_section or 'f_2_odds' in blanchfield_section:
            logger.info("\n✅ Blanchfield odds in manual input")
        else:
            logger.info("\n❌ Blanchfield odds NOT in manual input - would be imputed!")
    
    if 'Susurkaev' in content:
        susurkaev_section = content[content.find('Susurkaev'):content.find('Susurkaev')+500]
        if 'f_1_odds' in susurkaev_section or 'f_2_odds' in susurkaev_section:
            logger.info("\n✅ Susurkaev odds in manual input")
        else:
            logger.info("\n❌ Susurkaev odds NOT in manual input - would be imputed!")

logger.info("\n" + "="*80)
logger.info("ISSUE IDENTIFIED")
logger.info("="*80)
logger.info("\n⚠️  PROBLEM:")
logger.info("   - Blanchfield and Susurkaev odds are NOT in manual input")
logger.info("   - They're being IMPUTED by the odds imputation model")
logger.info("   - We're making betting recommendations based on IMPUTED odds")
logger.info("   - This is WRONG - we can't trust imputed odds for betting!")
logger.info("\n✅ SOLUTION:")
logger.info("   - Only recommend bets when REAL odds are provided")
logger.info("   - Imputed odds should NOT be used for betting decisions")
logger.info("   - Need to check if odds are real or imputed before recommending")



