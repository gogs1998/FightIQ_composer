"""Check Merab fight specifically"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)

df = pd.read_csv('../UFC_full_data_silver.csv')
df['event_date'] = pd.to_datetime(df['event_date'])

merab_fight = df[(df['event_date'].dt.year == 2025) & 
                 ((df['f_1_name'].str.contains('Merab', case=False, na=False)) | 
                  (df['f_2_name'].str.contains('Merab', case=False, na=False))) & 
                 (df['f_1_odds'].notna())]

logger.info('Merab fight with odds:')
logger.info(merab_fight[['event_date', 'f_1_name', 'f_2_name', 'f_1_odds', 'f_2_odds', 'winner']].to_string())

row = merab_fight.iloc[0]
logger.info('\nCurrent setup:')
logger.info('  f1={row["f_1_name"]} (odds: {row["f_1_odds"]})')
logger.info('  f2={row["f_2_name"]} (odds: {row["f_2_odds"]})')
logger.info('  Winner: {row["winner"]}')

logger.info('\nIf odds were swapped:')
logger.info('  f1 would be {row["f_2_name"]} (odds: {row["f_2_odds"]})')
logger.info('  f2 would be {row["f_1_name"]} (odds: {row["f_1_odds"]})')
logger.info('  Merab would have odds {row["f_2_odds"]} (favorite) instead of {row["f_1_odds"]} (underdog)')

