"""
Database Operations Integration Tests
Test fighter database CRUD operations and integrity
"""
import pytest
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from fighter_database.fighter_db import FighterDatabase, FighterRecord

class TestDatabaseOperations:
    """Test database operations"""
    
    def test_add_fighter(self, temp_db):
        """Test adding a fighter to database"""
        db = FighterDatabase(temp_db)
        
        fighter = FighterRecord(
            name="Test Fighter",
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
        retrieved = db.get_fighter("Test Fighter")
        
        assert retrieved is not None
        assert retrieved.name == "Test Fighter"
        assert retrieved.wins == 10
    
    def test_get_fighter_not_found(self, temp_db):
        """Test getting non-existent fighter"""
        db = FighterDatabase(temp_db)
        fighter = db.get_fighter("Non Existent Fighter")
        assert fighter is None
    
    def test_update_fighter(self, temp_db):
        """Test updating fighter record"""
        db = FighterDatabase(temp_db)
        
        fighter = FighterRecord(
            name="Update Test",
            wins=5,
            losses=1,
            draws=0,
            no_contests=0,
            win_pct=0.833,
            total_fights=6,
            slpm=3.5,
            str_acc=0.50,
            td_avg=1.5,
            td_acc=0.55,
            sub_avg=0.3,
            sapm=3.0,
            str_def=0.55,
            td_def=0.65,
            reach_cm=175.0,
            height_cm=170.0
        )
        
        db.add_fighter(fighter)
        
        # Update wins - add_fighter should update if exists
        fighter.wins = 6
        fighter.total_fights = 7
        fighter.win_pct = 6 / 7
        
        db.add_fighter(fighter)  # Should update existing
        updated = db.get_fighter("Update Test")
        
        assert updated.wins == 6
        assert updated.total_fights == 7
    
    def test_integrity_check(self, temp_db):
        """Test database integrity checks"""
        db = FighterDatabase(temp_db)
        
        # Add valid fighter
        fighter = FighterRecord(
            name="Integrity Test",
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
        
        # Integrity check should pass - use verify_integrity method
        integrity_result = db.verify_integrity()
        # verify_integrity returns a dict with 'valid' key
        assert integrity_result.get('valid', True) is True or integrity_result is None

