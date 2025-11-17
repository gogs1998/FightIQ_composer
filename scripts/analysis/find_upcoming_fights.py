"""Find upcoming UFC fights"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
from datetime import datetime, timedelta

df = pd.read_csv('../UFC_full_data_silver.csv')
df['event_date'] = pd.to_datetime(df['event_date'])

logger.info('Recent events (2025):')
recent = df[df['event_date'] >= '2025-01-01'].sort_values('event_date')
events = recent[['event_date', 'event_name']].drop_duplicates()
logger.info(events.head(20).to_string())

logger.info('\n\nUpcoming (next 7 days):')
today = datetime.now()
next_week = today + timedelta(days=7)
upcoming = df[(df['event_date'] >= today) & (df['event_date'] <= next_week)]
logger.info('Found {len(upcoming)} fights')
if len(upcoming) > 0:
    logger.info(upcoming[['event_date', 'event_name', 'f_1_name', 'f_2_name']].to_string())
else:
    logger.info('No upcoming fights in data. Checking next 30 days...')
    next_month = today + timedelta(days=30)
    upcoming = df[(df['event_date'] >= today) & (df['event_date'] <= next_month)]
    logger.info('Found {len(upcoming)} fights in next 30 days')
    if len(upcoming) > 0:
        logger.info(upcoming[['event_date', 'event_name', 'f_1_name', 'f_2_name']].head(20).to_string())



