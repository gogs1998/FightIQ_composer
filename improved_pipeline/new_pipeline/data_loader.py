"""
Stage 1: Data Loading with Validation
Loads raw data and validates structure
"""
import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
from typing import Tuple, List
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

class DataLoader:
    """
    Loads and validates raw UFC data
    """
    
    REQUIRED_COLUMNS = [
        'f_1_name', 'f_2_name', 'event_date',
        'f_1_fighter_w', 'f_1_fighter_l', 'f_1_fighter_d',
        'f_2_fighter_w', 'f_2_fighter_l', 'f_2_fighter_d',
        'f_1_fighter_TD_Avg', 'f_2_fighter_TD_Avg',
        'f_1_fighter_SlpM', 'f_2_fighter_SlpM',
        'f_1_fighter_Str_Acc', 'f_2_fighter_Str_Acc',
    ]
    
    def __init__(self, data_path: str = None):
        self.data_path = data_path or config.DATA_PATH
        self.raw_data = None
        self.validation_log = []
    
    def load(self) -> pd.DataFrame:
        """
        Load data and validate structure
        
        Returns:
            Validated DataFrame
            
        Raises:
            ValueError: If validation fails
        """
        logger.info("="*80)
        logger.info("STAGE 1: DATA LOADING")
        logger.info("="*80)
        
        # Load data
        logger.info("Loading data from: {self.data_path}")
        self.raw_data = pd.read_csv(self.data_path)
        self.raw_data['event_date'] = pd.to_datetime(self.raw_data['event_date'])
        
        # Validate
        self._validate_structure()
        self._validate_data_quality()
        
        logger.info("✅ Data loaded: {len(self.raw_data)} fights")
        logger.info("✅ Date range: {self.raw_data['event_date'].min()} to {self.raw_data['event_date'].max()}")
        
        return self.raw_data
    
    def _validate_structure(self):
        """Validate CSV structure"""
        logger.info("\nValidating structure...")
        
        # Check required columns exist
        missing_cols = [col for col in self.REQUIRED_COLUMNS if col not in self.raw_data.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
        
        self.validation_log.append("✅ All required columns present")
        logger.info("  ✅ All required columns present")
        
        # Check data types
        if not pd.api.types.is_datetime64_any_dtype(self.raw_data['event_date']):
            raise ValueError("event_date must be datetime")
        
        self.validation_log.append("✅ Data types correct")
        logger.info("  ✅ Data types correct")
    
    def _validate_data_quality(self):
        """Validate data quality"""
        logger.info("\nValidating data quality...")
        
        # Check for empty dataset
        if len(self.raw_data) == 0:
            raise ValueError("Dataset is empty")
        
        # Check for duplicate fights
        duplicates = self.raw_data.duplicated(subset=['f_1_name', 'f_2_name', 'event_date']).sum()
        if duplicates > 0:
            logger.info("  ⚠️  Warning: {duplicates} duplicate fights found")
        
        # Check for missing fighter names
        missing_f1 = self.raw_data['f_1_name'].isna().sum()
        missing_f2 = self.raw_data['f_2_name'].isna().sum()
        if missing_f1 > 0 or missing_f2 > 0:
            raise ValueError(f"Missing fighter names: f1={missing_f1}, f2={missing_f2}")
        
        self.validation_log.append("✅ Data quality checks passed")
        logger.info("  ✅ Data quality checks passed")
    
    def get_validation_log(self) -> List[str]:
        """Get validation log"""
        return self.validation_log

