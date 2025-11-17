"""
Add Feature Interactions Based on Feature Importance
Creates interaction features by multiplying top important features
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
import numpy as np
import pickle
import os
import src.data.config


def add_interactions_from_importance(X_train: pd.DataFrame, feature_importance_df: pd.DataFrame, 
                                    top_n: int = 5) -> pd.DataFrame:
    """
    Add interaction features by multiplying top N most important features
    
    Args:
        X_train: Training features DataFrame
        feature_importance_df: DataFrame with 'feature' and 'importance' columns
        top_n: Number of top features to create interactions for
    
    Returns:
        DataFrame with added interaction features
    """
    # Get top N features
    top_features = feature_importance_df.head(top_n)['feature'].tolist()
    
    # Only use features that exist in X_train
    top_features = [f for f in top_features if f in X_train.columns]
    
    logger.info("\nCreating interactions from top {len(top_features)} features:")
    logger.info("  Features: {', '.join(top_features[:5])}")
    
    X_with_interactions = X_train.copy()
    
    # Create pairwise interactions (multiply each pair)
    interaction_count = 0
    for i, feat1 in enumerate(top_features):
        for feat2 in top_features[i+1:]:  # Avoid duplicates
            interaction_name = f'{feat1}_x_{feat2}'
            if interaction_name not in X_with_interactions.columns:
                X_with_interactions[interaction_name] = (
                    X_with_interactions[feat1] * X_with_interactions[feat2]
                )
                interaction_count += 1
    
    logger.info("  Created {interaction_count} interaction features")
    
    return X_with_interactions


def add_interactions_to_all_sets(X_train: pd.DataFrame, X_val: pd.DataFrame, 
                                 X_test: pd.DataFrame, feature_importance_df: pd.DataFrame,
                                 top_n: int = 5) -> tuple:
    """
    Add interactions to train, validation, and test sets consistently
    """
    # Get top features
    top_features = feature_importance_df.head(top_n)['feature'].tolist()
    top_features = [f for f in top_features if f in X_train.columns]
    
    # Create interaction features for train set
    X_train_interactions = X_train.copy()
    X_val_interactions = X_val.copy()
    X_test_interactions = X_test.copy()
    
    interaction_count = 0
    for i, feat1 in enumerate(top_features):
        for feat2 in top_features[i+1:]:
            interaction_name = f'{feat1}_x_{feat2}'
            
            # Add to all sets
            X_train_interactions[interaction_name] = (
                X_train_interactions[feat1] * X_train_interactions[feat2]
            )
            X_val_interactions[interaction_name] = (
                X_val_interactions[feat1] * X_val_interactions[feat2]
            )
            X_test_interactions[interaction_name] = (
                X_test_interactions[feat1] * X_test_interactions[feat2]
            )
            interaction_count += 1
    
    logger.info("Added {interaction_count} interaction features to all sets")
    
    return X_train_interactions, X_val_interactions, X_test_interactions


if __name__ == "__main__":
    # Example: Load feature importance and add interactions
    logger.info("="*80)
    logger.info("FEATURE INTERACTION GENERATOR")
    logger.info("="*80)
    
    # This would typically be called from main pipeline after initial training
    # to identify top features, then retrain with interactions
    
    logger.info("\nThis script is meant to be integrated into the main pipeline.")
    logger.info("It will be called after initial model training to identify top features,")
    logger.info("then add interactions and retrain.")

