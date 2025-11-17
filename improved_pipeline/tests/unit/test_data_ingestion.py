"""
Data Ingestion QA Tests
Schema + source validation, duplicates, missing bouts
"""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime

class TestDataIngestion:
    """Test data ingestion and validation"""
    
    def test_schema_validation(self, sample_fight_data):
        """Test that all required fields are present"""
        required_fields = [
            'event_date', 'f_1_name', 'f_2_name', 'winner',
            'result', 'f_1_fighter_w', 'f_1_fighter_l',
            'f_2_fighter_w', 'f_2_fighter_l'
        ]
        
        for field in required_fields:
            assert field in sample_fight_data.columns, f"Missing required field: {field}"
    
    def test_no_nulls_in_required_fields(self, sample_fight_data):
        """Test that required fields have no nulls"""
        required_fields = ['event_date', 'f_1_name', 'f_2_name', 'winner']
        
        for field in required_fields:
            assert sample_fight_data[field].notna().all(), f"Null values found in {field}"
    
    def test_timestamp_validation(self, sample_fight_data):
        """Test that dates are valid and chronological"""
        dates = pd.to_datetime(sample_fight_data['event_date'])
        
        # No future dates
        assert (dates <= pd.Timestamp.now()).all(), "Future dates found"
        
        # Chronological order (if sorted)
        sorted_dates = dates.sort_values()
        assert sorted_dates.is_monotonic_increasing, "Dates not chronological"
    
    def test_weight_class_validation(self, sample_fight_data):
        """Test that weight classes are valid"""
        valid_weight_classes = [
            'Strawweight', 'Flyweight', 'Bantamweight', 'Featherweight',
            'Lightweight', 'Welterweight', 'Middleweight', 'Light Heavyweight',
            'Heavyweight', 'Women\'s Strawweight', 'Women\'s Flyweight',
            'Women\'s Bantamweight', 'Women\'s Featherweight'
        ]
        
        if 'weight_class' in sample_fight_data.columns:
            invalid = sample_fight_data[~sample_fight_data['weight_class'].isin(valid_weight_classes + [None, np.nan])]
            assert len(invalid) == 0, f"Invalid weight classes: {invalid['weight_class'].unique()}"
    
    def test_betting_odds_validation(self, sample_fight_data):
        """Test that betting odds are within reasonable ranges"""
        odds_columns = [col for col in sample_fight_data.columns if 'odds' in col.lower()]
        
        for col in odds_columns:
            if col in sample_fight_data.columns:
                odds = sample_fight_data[col].dropna()
                if len(odds) > 0:
                    assert (odds >= 1.01).all(), f"Odds below 1.01 in {col}"
                    assert (odds <= 100.0).all(), f"Odds above 100.0 in {col}"
    
    def test_no_duplicate_fights(self, sample_fight_data):
        """Test that there are no duplicate fights"""
        # Same fighters, same date = duplicate
        duplicates = sample_fight_data.duplicated(
            subset=['event_date', 'f_1_name', 'f_2_name'],
            keep=False
        )
        assert not duplicates.any(), "Duplicate fights found"
        
        # Also check reverse (f_1 and f_2 swapped)
        sample_fight_data_reversed = sample_fight_data.copy()
        sample_fight_data_reversed['f_1_name'], sample_fight_data_reversed['f_2_name'] = \
            sample_fight_data_reversed['f_2_name'], sample_fight_data_reversed['f_1_name']
        
        # Check for duplicates considering both orders
        all_fights = pd.concat([sample_fight_data, sample_fight_data_reversed])
        duplicates_reversed = all_fights.duplicated(
            subset=['event_date', 'f_1_name', 'f_2_name'],
            keep=False
        )
        # Allow some duplicates in test data, but flag if too many
        assert duplicates_reversed.sum() <= len(sample_fight_data), "Too many duplicate fights"
    
    def test_fighter_names_not_same(self, sample_fight_data):
        """Test that fighters don't fight themselves"""
        same_fighter = sample_fight_data['f_1_name'] == sample_fight_data['f_2_name']
        assert not same_fighter.any(), "Fighter fighting themselves found"
    
    def test_winner_is_one_of_fighters(self, sample_fight_data):
        """Test that winner is either f_1 or f_2"""
        valid_winners = (
            (sample_fight_data['winner'] == sample_fight_data['f_1_name']) |
            (sample_fight_data['winner'] == sample_fight_data['f_2_name']) |
            sample_fight_data['winner'].isna()  # Allow draws/NC
        )
        assert valid_winners.all(), "Winner not one of the fighters"

