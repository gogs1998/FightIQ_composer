"""
Find fighter names in dataset - helps match exact spelling
"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import sys

df = pd.read_csv('../UFC_full_data_silver.csv')

if len(sys.argv) > 1:
    search_term = sys.argv[1].lower()
    logger.info("Searching for: '{search_term}'")
    logger.info("="*80)
    
    # Search in f_1_name
    f1_matches = df[df['f_1_name'].str.lower().str.contains(search_term, na=False)]['f_1_name'].unique()
    # Search in f_2_name
    f2_matches = df[df['f_2_name'].str.lower().str.contains(search_term, na=False)]['f_2_name'].unique()
    
    all_matches = sorted(set(list(f1_matches) + list(f2_matches)))
    
    if len(all_matches) > 0:
        logger.info("Found {len(all_matches)} matches:")
        for name in all_matches:
            logger.info("  - {name}")
    else:
        logger.info("No matches found. Try a different search term.")
else:
    logger.info("Usage: python find_fighter_names.py 'Fighter Name'")
    logger.info("\nExample:")
    logger.info("  python find_fighter_names.py 'Jones'")
    logger.info("  python find_fighter_names.py 'Jon Jones'")



