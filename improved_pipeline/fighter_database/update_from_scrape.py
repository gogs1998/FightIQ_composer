"""
Update fighter database when new fights are scraped
This is called automatically after scraping new fights
"""
from fighter_db import FighterDatabase, FighterRecord
from utils.logger import get_logger
logger = get_logger(__name__)
from datetime import datetime

def update_from_scraped_fight(fight_data: dict):
    """
    Update database from a scraped fight
    
    Args:
        fight_data: Dict with keys:
            - event_date: Fight date
            - event_name: Event name
            - fighter_1: Fighter 1 name
            - fighter_2: Fighter 2 name
            - winner: Winner name (optional)
            - method: Method (optional)
            - round: Round (optional)
            - time: Time (optional)
            - f1_stats: Fighter 1 stats dict (optional)
            - f2_stats: Fighter 2 stats dict (optional)
    """
    db = FighterDatabase()
    
    # Add fighters if they don't exist
    if 'f1_stats' in fight_data:
        f1_record = FighterRecord(**fight_data['f1_stats'])
        db.add_fighter(f1_record, validate=True)
    
    if 'f2_stats' in fight_data:
        f2_record = FighterRecord(**fight_data['f2_stats'])
        db.add_fighter(f2_record, validate=True)
    
    # Add fight to history
    db.add_fight(
        event_date=fight_data['event_date'],
        event_name=fight_data.get('event_name'),
        fighter_1=fight_data['fighter_1'],
        fighter_2=fight_data['fighter_2'],
        winner=fight_data.get('winner'),
        method=fight_data.get('method'),
        round=fight_data.get('round'),
        time=fight_data.get('time'),
        update_records=True  # Auto-update records
    )
    
    # Verify integrity after update
    integrity = db.verify_integrity()
    if integrity['status'] != 'pass':
        raise ValueError(f"Integrity check failed after update: {integrity['issues']}")
    
    return True

def batch_update_from_scrapes(fights: list):
    """Update database from multiple scraped fights"""
    db = FighterDatabase()
    
    for fight_data in fights:
        try:
            update_from_scraped_fight(fight_data)
        except Exception as e:
            logger.info("Error updating fight {fight_data.get('fighter_1')} vs {fight_data.get('fighter_2')}: {e}")
            raise
    
    # Final integrity check
    integrity = db.verify_integrity()
    return integrity



