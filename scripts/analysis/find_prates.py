"""Find Carlos Prates"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)

df = pd.read_csv('../UFC_full_data_silver.csv')

# Search for Prates
prates = df[df['f_1_name'].str.contains('Prates', case=False, na=False) | 
            df['f_2_name'].str.contains('Prates', case=False, na=False)]

logger.info('Carlos Prates matches:')
if len(prates) > 0:
    logger.info(prates[['f_1_name', 'f_2_name', 'event_date', 'event_name']].to_string())
else:
    logger.info('No matches found')
    
# Search for Machado Garry (he fought Prates)
logger.info('\n\nSearching for Machado Garry:')
machado = df[df['f_1_name'].str.contains('Machado', case=False, na=False) | 
             df['f_2_name'].str.contains('Machado', case=False, na=False)]
if len(machado) > 0:
    logger.info(machado[['f_1_name', 'f_2_name', 'event_date', 'event_name']].head(10).to_string())



