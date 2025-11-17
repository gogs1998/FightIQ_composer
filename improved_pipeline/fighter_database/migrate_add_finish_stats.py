"""
Migration script to add finish statistics columns to existing database
"""
import sqlite3
from utils.logger import get_logger
logger = get_logger(__name__)
from fighter_db import FighterDatabase

def migrate_database(db_path: str = 'fighters.db'):
    """Add finish statistics columns to existing database"""
    logger.info("="*80)
    logger.info("MIGRATING DATABASE: Adding Finish Statistics")
    logger.info("="*80)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(fighters)")
        columns = [col[1] for col in cursor.fetchall()]
        
        new_columns = [
            ('ko_tko_wins', 'INTEGER DEFAULT 0'),
            ('submission_wins', 'INTEGER DEFAULT 0'),
            ('decision_wins', 'INTEGER DEFAULT 0'),
            ('ko_tko_losses', 'INTEGER DEFAULT 0'),
            ('submission_losses', 'INTEGER DEFAULT 0'),
            ('decision_losses', 'INTEGER DEFAULT 0'),
            ('finish_rate', 'REAL DEFAULT 0.0'),
            ('ko_tko_rate', 'REAL DEFAULT 0.0'),
            ('submission_rate', 'REAL DEFAULT 0.0'),
            ('decision_rate', 'REAL DEFAULT 0.0'),
        ]
        
        for col_name, col_type in new_columns:
            if col_name not in columns:
                logger.info("  Adding column: {col_name}")
                cursor.execute(f'ALTER TABLE fighters ADD COLUMN {col_name} {col_type}')
            else:
                logger.info("  Column already exists: {col_name}")
        
        conn.commit()
        logger.info("\n✅ Migration complete!")
        
    except Exception as e:
        conn.rollback()
        logger.info("\n❌ Migration failed: {e}")
        raise
    finally:
        conn.close()

if __name__ == '__main__':
    migrate_database('fighters.db')



