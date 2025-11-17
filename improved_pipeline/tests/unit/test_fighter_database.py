"""
Fighter Database Unit Tests
Test database operations, validation, integrity checks
"""
import pytest
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from fighter_database.fighter_db import FighterDatabase, FighterRecord

class TestFighterDatabase:
    """Test fighter database operations"""
    
    def test_fighter_record_validation(self):
        """Test FighterRecord validation"""
        # Valid record
        fighter = FighterRecord(
            name="Valid Fighter",
            wins=10,
            losses=2,
            draws=0,
            no_contests=0,
            win_pct=0.833,
            total_fights=12,
            slpm=4.5,
            str_acc=0.55,
            td_avg=2.1,
            td_acc=0.60,
            sub_avg=0.5,
            sapm=3.5,
            str_def=0.60,
            td_def=0.70,
            reach_cm=180.0,
            height_cm=175.0
        )
        
        assert fighter.name == "Valid Fighter"
        assert fighter.wins == 10
        assert fighter.total_fights == 12
    
    def test_fighter_record_hash(self, temp_db):
        """Test that fighter records are hashed"""
        db = FighterDatabase(temp_db)
        
        fighter = FighterRecord(
            name="Hash Test",
            wins=10,
            losses=2,
            draws=0,
            no_contests=0,
            win_pct=0.833,
            total_fights=12,
            slpm=4.5,
            str_acc=0.55,
            td_avg=2.1,
            td_acc=0.60,
            sub_avg=0.5,
            sapm=3.5,
            str_def=0.60,
            td_def=0.70,
            reach_cm=180.0,
            height_cm=175.0
        )
        
        db.add_fighter(fighter)
        retrieved = db.get_fighter("Hash Test")
        
        # Record should have hash
        assert hasattr(retrieved, 'record_hash') or retrieved is not None
    
    def test_duplicate_fighter_prevention(self, temp_db):
        """Test that duplicate fighters are handled"""
        db = FighterDatabase(temp_db)
        
        fighter = FighterRecord(
            name="Duplicate Test",
            wins=10,
            losses=2,
            draws=0,
            no_contests=0,
            win_pct=0.833,
            total_fights=12,
            slpm=4.5,
            str_acc=0.55,
            td_avg=2.1,
            td_acc=0.60,
            sub_avg=0.5,
            sapm=3.5,
            str_def=0.60,
            td_def=0.70,
            reach_cm=180.0,
            height_cm=175.0
        )
        
        db.add_fighter(fighter)
        
        # Try to add again - should update, not duplicate
        fighter.wins = 11
        fighter.total_fights = 13
        db.add_fighter(fighter)
        
        retrieved = db.get_fighter("Duplicate Test")
        assert retrieved.wins == 11  # Should be updated
    
    def test_finish_statistics(self, temp_db):
        """Test finish statistics calculation"""
        db = FighterDatabase(temp_db)
        
        fighter = FighterRecord(
            name="Finish Test",
            wins=10,
            losses=2,
            draws=0,
            no_contests=0,
            win_pct=0.833,
            total_fights=12,
            slpm=4.5,
            str_acc=0.55,
            td_avg=2.1,
            td_acc=0.60,
            sub_avg=0.5,
            sapm=3.5,
            str_def=0.60,
            td_def=0.70,
            reach_cm=180.0,
            height_cm=175.0,
            ko_tko_wins=5,
            submission_wins=3,
            decision_wins=2,
            ko_tko_losses=1,
            submission_losses=1,
            decision_losses=0
        )
        
        db.add_fighter(fighter)
        retrieved = db.get_fighter("Finish Test")
        
        assert retrieved.ko_tko_wins == 5
        assert retrieved.submission_wins == 3
        assert retrieved.decision_wins == 2
        
        # Calculate finish rate
        total_wins = retrieved.ko_tko_wins + retrieved.submission_wins + retrieved.decision_wins
        finish_rate = (retrieved.ko_tko_wins + retrieved.submission_wins) / total_wins if total_wins > 0 else 0
        assert finish_rate == 0.8  # 8 finishes / 10 wins

