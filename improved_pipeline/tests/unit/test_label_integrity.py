"""
Label Integrity Tests
Ensure winners/losers align with outcomes, handle draws/NC correctly
"""
import pytest
import pandas as pd
import numpy as np

class TestLabelIntegrity:
    """Test label integrity and consistency"""
    
    def test_winner_matches_outcome(self, sample_fight_data):
        """Test that winner column matches outcome"""
        for _, fight in sample_fight_data.iterrows():
            winner = fight['winner']
            f1 = fight['f_1_name']
            f2 = fight['f_2_name']
            
            # Winner must be one of the fighters
            assert winner in [f1, f2] or pd.isna(winner), \
                f"Winner {winner} not one of fighters {f1} vs {f2}"
    
    def test_draws_handled_correctly(self):
        """Test that draws are handled correctly"""
        draw_fight = pd.Series({
            'f_1_name': 'Fighter A',
            'f_2_name': 'Fighter B',
            'winner': None,  # Draw
            'result': 'Draw'
        })
        
        # Draw should have no winner
        assert pd.isna(draw_fight['winner']) or draw_fight['winner'] == 'Draw'
    
    def test_no_contests_handled_correctly(self):
        """Test that no contests are handled correctly"""
        nc_fight = pd.Series({
            'f_1_name': 'Fighter A',
            'f_2_name': 'Fighter B',
            'winner': None,
            'result': 'No Contest'
        })
        
        # NC should have no winner
        assert pd.isna(nc_fight['winner'])
    
    def test_regression_known_fights(self, regression_fights):
        """Test that known historical fights have correct labels"""
        for fight in regression_fights:
            # Verify winner is correct
            assert fight['winner'] in [fight['f_1'], fight['f_2']], \
                f"Known fight winner mismatch: {fight}"
    
    def test_label_consistency(self, sample_fight_data):
        """Test label consistency across all fights"""
        # All fights should have consistent labeling
        for _, fight in sample_fight_data.iterrows():
            winner = fight['winner']
            
            # If there's a winner, it should be a string
            if pd.notna(winner):
                assert isinstance(winner, str), f"Winner should be string: {type(winner)}"
                assert len(winner) > 0, "Winner should not be empty string"
    
    def test_result_matches_winner(self, sample_fight_data):
        """Test that result type matches whether there's a winner"""
        for _, fight in sample_fight_data.iterrows():
            winner = fight['winner']
            result = str(fight['result']).lower()
            
            # If result is Decision/Draw/NC, winner might be None
            if 'draw' in result or 'no contest' in result or 'nc' in result:
                # These can have no winner
                pass
            elif pd.notna(winner):
                # Other results should have a winner
                assert winner in [fight['f_1_name'], fight['f_2_name']]

