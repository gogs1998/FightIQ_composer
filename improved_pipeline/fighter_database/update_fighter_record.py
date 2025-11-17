"""
Manually update fighter records when dataset is outdated
Use this to fix records like Merab (18-4 should be 21-4)
"""
import sys
from utils.logger import get_logger
logger = get_logger(__name__)
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fighter_database.fighter_db import FighterDatabase, FighterRecord

def update_fighter(name: str, wins: int, losses: int, draws: int = 0, 
                  no_contests: int = 0, **stats):
    """
    Update a fighter's record manually
    
    Example:
        update_fighter('Merab Dvalishvili', wins=21, losses=4, draws=0)
        update_fighter('Sean O\'Malley', wins=18, losses=3, draws=0)
    """
    db = FighterDatabase('fighters.db')
    
    # Get existing fighter
    existing = db.get_fighter(name)
    if existing is None:
        logger.info("❌ Fighter '{name}' not found in database")
        return False
    
    logger.info("Updating {name}...")
    logger.info("  Current: {existing.wins}-{existing.losses}-{existing.draws} ({existing.total_fights} fights)")
    logger.info("  New: {wins}-{losses}-{draws} ({wins + losses + draws} fights)")
    
    # Create updated record
    total_fights = wins + losses + draws + no_contests
    win_pct = wins / (total_fights + 1) if total_fights > 0 else 0.0
    
    updated = FighterRecord(
        name=name,
        wins=wins,
        losses=losses,
        draws=draws,
        no_contests=no_contests,
        total_fights=total_fights,
        win_pct=win_pct,
        td_avg=stats.get('td_avg', existing.td_avg),
        slpm=stats.get('slpm', existing.slpm),
        str_acc=stats.get('str_acc', existing.str_acc),
        sapm=stats.get('sapm', existing.sapm),
        str_def=stats.get('str_def', existing.str_def),
        td_acc=stats.get('td_acc', existing.td_acc),
        td_def=stats.get('td_def', existing.td_def),
        sub_avg=stats.get('sub_avg', existing.sub_avg),
        height_cm=stats.get('height_cm', existing.height_cm),
        reach_cm=stats.get('reach_cm', existing.reach_cm),
        weight_lbs=stats.get('weight_lbs', existing.weight_lbs),
        stance=stats.get('stance', existing.stance),
        dob=stats.get('dob', existing.dob),
        last_fight_date=stats.get('last_fight_date', existing.last_fight_date),
    )
    
    # Update in database
    try:
        db.add_fighter(updated, validate=True)
        logger.info("  ✅ Updated successfully")
        
        # Verify
        verified = db.get_fighter(name)
        logger.info("  Verified: {verified.wins}-{verified.losses}-{verified.draws}")
        return True
    except Exception as e:
        logger.info("  ❌ Error: {e}")
        return False

if __name__ == '__main__':
    # Example: Update Merab and Sean
    logger.info("="*80)
    logger.info("UPDATING FIGHTER RECORDS")
    logger.info("="*80)
    
    # Update Merab (should be 21-4-0)
    update_fighter('Merab Dvalishvili', wins=21, losses=4, draws=0)
    
    # Update Sean (should be 18-3-0)
    update_fighter('Sean O\'Malley', wins=18, losses=3, draws=0)
    
    logger.info("\n" + "="*80)
    logger.info("UPDATE COMPLETE")
    logger.info("="*80)



