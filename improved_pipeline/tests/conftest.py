"""
Pytest configuration and fixtures
"""
import pytest
import pandas as pd
import numpy as np
import os
import sys
import tempfile
import shutil
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

@pytest.fixture
def temp_db():
    """Create temporary database for testing"""
    temp_dir = tempfile.mkdtemp()
    db_path = os.path.join(temp_dir, 'test_fighters.db')
    yield db_path
    shutil.rmtree(temp_dir)

@pytest.fixture
def sample_fight_data():
    """Sample fight data for testing"""
    return pd.DataFrame({
        'event_date': ['2024-01-01', '2024-02-01', '2024-03-01'],
        'f_1_name': ['Fighter A', 'Fighter B', 'Fighter A'],
        'f_2_name': ['Fighter B', 'Fighter C', 'Fighter C'],
        'winner': ['Fighter A', 'Fighter B', 'Fighter C'],
        'result': ['KO/TKO', 'Decision', 'Submission'],
        'f_1_fighter_w': [10, 5, 11],
        'f_1_fighter_l': [2, 3, 2],
        'f_1_fighter_d': [0, 0, 0],
        'f_2_fighter_w': [8, 7, 6],
        'f_2_fighter_l': [3, 2, 4],
        'f_2_fighter_d': [0, 0, 0],
        'f_1_fighter_SlpM': [4.5, 3.2, 4.6],
        'f_2_fighter_SlpM': [3.8, 4.1, 3.5],
        'f_1_fighter_Str_Acc': [0.55, 0.48, 0.56],
        'f_2_fighter_Str_Acc': [0.52, 0.50, 0.49],
        'f_1_fighter_TD_Avg': [2.1, 1.5, 2.2],
        'f_2_fighter_TD_Avg': [1.8, 2.0, 1.6],
        'weight_class': ['Lightweight', 'Welterweight', 'Lightweight'],
        'title_fight': [False, True, False],
        'num_rounds': [3, 5, 3],
    })

@pytest.fixture
def golden_fixture_fight():
    """Golden fixture - known fight with expected features"""
    return {
        'input': {
            'f_1_name': 'Test Fighter 1',
            'f_2_name': 'Test Fighter 2',
            'f_1_fighter_w': 10,
            'f_1_fighter_l': 2,
            'f_2_fighter_w': 8,
            'f_2_fighter_l': 3,
            'f_1_fighter_SlpM': 4.5,
            'f_2_fighter_SlpM': 3.8,
            'f_1_fighter_reach_cm': 180.0,
            'f_2_fighter_reach_cm': 175.0,
        },
        'expected_features': {
            'win_pct_diff': (10/12) - (8/11),  # ~0.833 - 0.727 = 0.106
            'slpm_diff': 4.5 - 3.8,  # 0.7
            'reach_diff': 180.0 - 175.0,  # 5.0
        }
    }

@pytest.fixture
def regression_fights():
    """Known historical fights for regression testing"""
    return [
        {
            'date': '2023-11-11',
            'f_1': 'Jon Jones',
            'f_2': 'Ciryl Gane',
            'winner': 'Jon Jones',
            'method': 'Submission',
            'round': 1,
        },
        {
            'date': '2023-07-29',
            'f_1': 'Alexander Volkanovski',
            'f_2': 'Yair Rodriguez',
            'winner': 'Alexander Volkanovski',
            'method': 'KO/TKO',
            'round': 3,
        },
    ]

@pytest.fixture(scope='session')
def test_data_path():
    """Path to test data directory"""
    return Path(__file__).parent / 'fixtures' / 'test_data'

@pytest.fixture
def mock_raw_data():
    """Mock raw data for testing"""
    return pd.DataFrame({
        'event_date': pd.date_range('2020-01-01', periods=100, freq='M'),
        'f_1_name': [f'Fighter_{i%10}' for i in range(100)],
        'f_2_name': [f'Fighter_{(i+1)%10}' for i in range(100)],
        'winner': [f'Fighter_{i%10}' if i%2 == 0 else f'Fighter_{(i+1)%10}' for i in range(100)],
        'result': ['KO/TKO' if i%3 == 0 else 'Decision' if i%3 == 1 else 'Submission' for i in range(100)],
    })

