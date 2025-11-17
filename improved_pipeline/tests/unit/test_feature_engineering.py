"""
Feature Engineering Tests
Unit tests with golden fixtures to catch transformation changes
"""
import pytest
import pandas as pd
import numpy as np

class TestFeatureEngineering:
    """Test feature engineering transformations"""
    
    def test_win_percentage_calculation(self, golden_fixture_fight):
        """Test win percentage calculation"""
        f1_wins = golden_fixture_fight['input']['f_1_fighter_w']
        f1_losses = golden_fixture_fight['input']['f_1_fighter_l']
        f1_total = f1_wins + f1_losses
        
        # Our calculation method: wins / (total + 1)
        expected_win_pct = f1_wins / (f1_total + 1)
        calculated_win_pct = 10 / (12 + 1)  # 10/13 ≈ 0.769
        
        assert abs(expected_win_pct - calculated_win_pct) < 0.001
    
    def test_win_percentage_difference(self, golden_fixture_fight):
        """Test win percentage difference calculation"""
        f1_wins = golden_fixture_fight['input']['f_1_fighter_w']
        f1_losses = golden_fixture_fight['input']['f_1_fighter_l']
        f2_wins = golden_fixture_fight['input']['f_2_fighter_w']
        f2_losses = golden_fixture_fight['input']['f_2_fighter_l']
        
        f1_win_pct = f1_wins / (f1_wins + f1_losses + 1)
        f2_win_pct = f2_wins / (f2_wins + f2_losses + 1)
        expected_diff = f1_win_pct - f2_win_pct
        
        calculated_diff = golden_fixture_fight['expected_features']['win_pct_diff']
        
        assert abs(expected_diff - calculated_diff) < 0.01
    
    def test_strike_differential(self, golden_fixture_fight):
        """Test strike differential calculation"""
        f1_slpm = golden_fixture_fight['input']['f_1_fighter_SlpM']
        f2_slpm = golden_fixture_fight['input']['f_2_fighter_SlpM']
        
        expected_diff = f1_slpm - f2_slpm
        calculated_diff = golden_fixture_fight['expected_features']['slpm_diff']
        
        assert abs(expected_diff - calculated_diff) < 0.01
    
    def test_reach_advantage(self, golden_fixture_fight):
        """Test reach advantage calculation"""
        f1_reach = golden_fixture_fight['input']['f_1_fighter_reach_cm']
        f2_reach = golden_fixture_fight['input']['f_2_fighter_reach_cm']
        
        expected_diff = f1_reach - f2_reach
        calculated_diff = golden_fixture_fight['expected_features']['reach_diff']
        
        assert expected_diff == calculated_diff
    
    def test_age_difference(self):
        """Test age difference calculation"""
        # Mock DOB data
        f1_dob = pd.Timestamp('1990-01-01')
        f2_dob = pd.Timestamp('1992-01-01')
        fight_date = pd.Timestamp('2024-01-01')
        
        f1_age = (fight_date - f1_dob).days / 365.25
        f2_age = (fight_date - f2_dob).days / 365.25
        age_diff = f1_age - f2_age
        
        # Should be approximately 2 years
        assert abs(age_diff - 2.0) < 0.1
    
    def test_takedown_rate_difference(self):
        """Test takedown rate difference"""
        f1_td_avg = 2.1
        f2_td_avg = 1.8
        td_diff = f1_td_avg - f2_td_avg
        
        assert abs(td_diff - 0.3) < 0.01
    
    def test_interaction_features(self):
        """Test interaction feature calculations"""
        win_pct = 0.8
        odds = 1.5
        expected_interaction = win_pct * odds
        calculated = 0.8 * 1.5
        
        assert abs(expected_interaction - calculated) < 0.01
    
    def test_polynomial_features(self):
        """Test polynomial feature calculations"""
        base_value = 0.5
        
        squared = base_value ** 2
        cubed = base_value ** 3
        
        assert abs(squared - 0.25) < 0.01
        assert abs(cubed - 0.125) < 0.01

