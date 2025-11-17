"""
API Endpoints Integration Tests
Test REST API and web API endpoints
"""
import pytest
import os
import sys
import json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

class TestAPIEndpoints:
    """Test API endpoints"""
    
    def test_get_fighter_json(self, temp_db):
        """Test getting fighter as JSON"""
        try:
            from fighter_database.web_api import FighterWebAPI
            from fighter_database.fighter_db import FighterDatabase, FighterRecord
            
            # Add test fighter
            db = FighterDatabase(temp_db)
            fighter = FighterRecord(
                name="API Test Fighter",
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
            
            # Test API
            api = FighterWebAPI(temp_db)
            result = api.get_fighter_json("API Test Fighter")
            
            assert result is not None
            assert result['name'] == "API Test Fighter"
            assert result['wins'] == 10
            
        except ImportError:
            pytest.skip("API modules not available")
    
    def test_get_all_fighters_json(self, temp_db):
        """Test getting all fighters as JSON"""
        try:
            from fighter_database.web_api import FighterWebAPI
            from fighter_database.fighter_db import FighterDatabase, FighterRecord
            
            db = FighterDatabase(temp_db)
            
            # Add multiple fighters
            for i in range(3):
                fighter = FighterRecord(
                    name=f"Fighter {i}",
                    wins=5+i,
                    losses=1,
                    draws=0,
                    no_contests=0,
                    win_pct=0.8,
                    total_fights=6+i,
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
            
            api = FighterWebAPI(temp_db)
            result = api.get_all_fighters_json()
            
            assert isinstance(result, list)
            assert len(result) == 3
            
        except ImportError:
            pytest.skip("API modules not available")

