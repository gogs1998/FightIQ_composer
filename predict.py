"""
Prediction Script for UFC Fights
Loads trained model and makes predictions on new fight data
"""

import pickle
import pandas as pd
import numpy as np
from src.data.data_preprocessing import DataPreprocessor


def load_model_and_preprocessor():
    """Load the saved best model and preprocessor"""
    # Load preprocessor
    with open('results/preprocessor.pkl', 'rb') as f:
        preprocessor = pickle.load(f)
    
    # Find best model file
    import os
    model_files = [f for f in os.listdir('results') if f.startswith('best_model_') and f.endswith('.pkl')]
    if not model_files:
        raise FileNotFoundError("No trained model found. Please run main_pipeline.py first.")
    
    model_name = model_files[0].replace('best_model_', '').replace('.pkl', '')
    with open(f'results/{model_files[0]}', 'rb') as f:
        model = pickle.load(f)
    
    return model, preprocessor, model_name


def predict_fight(fighter1_name: str, fighter2_name: str, 
                  fight_data: pd.DataFrame, 
                  model, preprocessor: DataPreprocessor) -> dict:
    """
    Predict the outcome of a fight between two fighters.
    
    Args:
        fighter1_name: Name of fighter 1
        fighter2_name: Name of fighter 2
        fight_data: DataFrame with fight data (must match original schema)
        model: Trained model
        preprocessor: DataPreprocessor instance
    
    Returns:
        Dictionary with prediction probabilities and winner
    """
    # Prepare features using the preprocessor
    features_df, _ = preprocessor.prepare_features()
    
    # Find the fight in the data
    fight_row = fight_data[
        ((fight_data['f_1_name'] == fighter1_name) & (fight_data['f_2_name'] == fighter2_name)) |
        ((fight_data['f_1_name'] == fighter2_name) & (fight_data['f_2_name'] == fighter1_name))
    ]
    
    if len(fight_row) == 0:
        raise ValueError(f"Fight between {fighter1_name} and {fighter2_name} not found in data")
    
    # Get features for this fight
    fight_idx = fight_row.index[0]
    X_fight = features_df.iloc[[fight_idx]].drop(columns=['event_date'], errors='ignore')
    
    # Handle missing values
    X_fight = X_fight.fillna(X_fight.median())
    X_fight = X_fight.fillna(0)
    
    # Make prediction
    proba = model.predict_proba(X_fight)[0]
    prediction = model.predict(X_fight)[0]
    
    # Determine winner
    if prediction == 1:
        winner = fighter1_name
        winner_prob = proba[1]
    else:
        winner = fighter2_name
        winner_prob = proba[0]
    
    return {
        'fighter1': fighter1_name,
        'fighter2': fighter2_name,
        'predicted_winner': winner,
        'fighter1_win_probability': proba[1],
        'fighter2_win_probability': proba[0],
        'confidence': max(proba)
    }


def predict_from_csv(csv_path: str, output_path: str = 'predictions.csv'):
    """
    Make predictions for all fights in a CSV file.
    
    Args:
        csv_path: Path to CSV file with fight data
        output_path: Path to save predictions
    """
    # Load model and preprocessor
    model, preprocessor, model_name = load_model_and_preprocessor()
    
    # Load fight data
    fight_data = pd.read_csv(csv_path)
    
    # Prepare features
    features_df, _ = preprocessor.prepare_features()
    
    # Get test set (2025) or all data
    features_df['event_date'] = pd.to_datetime(features_df['event_date'])
    X = features_df.drop(columns=['event_date'], errors='ignore')
    
    # Handle missing values
    X = X.fillna(X.median())
    X = X.fillna(0)
    
    # Make predictions
    predictions = model.predict(X)
    probabilities = model.predict_proba(X)
    
    # Create results DataFrame
    results = pd.DataFrame({
        'fighter1': fight_data['f_1_name'],
        'fighter2': fight_data['f_2_name'],
        'predicted_winner': [fight_data['f_1_name'].iloc[i] if pred == 1 
                           else fight_data['f_2_name'].iloc[i] 
                           for i, pred in enumerate(predictions)],
        'fighter1_win_probability': probabilities[:, 1],
        'fighter2_win_probability': probabilities[:, 0],
        'confidence': np.max(probabilities, axis=1),
        'event_date': fight_data['event_date']
    })
    
    # Save predictions
    results.to_csv(output_path, index=False)
    print(f"Predictions saved to {output_path}")
    
    return results


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        csv_path = sys.argv[1]
        output_path = sys.argv[2] if len(sys.argv) > 2 else 'predictions.csv'
        predict_from_csv(csv_path, output_path)
    else:
        print("Usage: python predict.py <input_csv> [output_csv]")
        print("\nExample: python predict.py UFC_full_data_silver.csv predictions.csv")






