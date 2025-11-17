"""
Manual UFC 322 Predictions
==========================

If UFC 322 fights aren't in the dataset, use this script to add them manually.
You'll need to provide:
- Fighter names (must match dataset exactly)
- Event date
- Optional: betting odds

Then get full transparent predictions.
"""

import pandas as pd
from utils.logger import get_logger
logger = get_logger(__name__)
from predict_ufc_322 import TransparentPredictor

# UFC 322 FIGHTS - ADD THEM HERE
# Format: {'f_1_name': 'Fighter 1', 'f_2_name': 'Fighter 2', 'event_date': 'YYYY-MM-DD', 
#          'event_name': 'UFC 322', 'f_1_odds': 1.50, 'f_2_odds': 2.50}

UFC_322_FIGHTS = [
    # MAIN CARD
    # Main Event: Welterweight Title
    {
        'f_1_name': 'Jack Della Maddalena',
        'f_2_name': 'Islam Makhachev',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 3.40,  # REAL ODDS from screenshot
        'f_2_odds': 1.33   # REAL ODDS from screenshot
    },
    # Co-Main Event: Women's Flyweight Title
    {
        'f_1_name': 'Valentina Shevchenko',
        'f_2_name': 'Zhang Weili',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 1.72,  # REAL ODDS from screenshot
        'f_2_odds': 2.10   # REAL ODDS from screenshot
    },
    # Welterweight Bout
    {
        'f_1_name': 'Sean Brady',
        'f_2_name': 'Michael Morales',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 1.72,  # REAL ODDS from screenshot
        'f_2_odds': 2.10   # REAL ODDS from screenshot
    },
    # Welterweight Bout  
    {
        'f_1_name': 'Leon Edwards',
        'f_2_name': 'Carlos Prates',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 2.50,  # REAL ODDS from screenshot
        'f_2_odds': 1.57   # REAL ODDS from screenshot
    },
    # Lightweight Bout
    {
        'f_1_name': 'Beneil Dariush',
        'f_2_name': 'Benoit Saint Denis',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 2.50,  # REAL ODDS from screenshot
        'f_2_odds': 1.57   # REAL ODDS from screenshot
    },
    
    # PRELIMINARY CARD
    # Middleweight Bout
    {
        'f_1_name': 'Bo Nickal',
        'f_2_name': 'Rodolfo Vieira',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 1.40,  # REAL ODDS from screenshot
        'f_2_odds': 3.00   # REAL ODDS from screenshot
    },
    # Middleweight Bout
    {
        'f_1_name': 'Roman Kopylov',
        'f_2_name': 'Gregory Rodrigues',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 2.50,  # REAL ODDS from screenshot
        'f_2_odds': 1.57   # REAL ODDS from screenshot
    },
    # Women's Flyweight Bout
    {
        'f_1_name': 'Erin Blanchfield',
        'f_2_name': 'Tracy Cortez',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 1.40,  # REAL ODDS from screenshot
        'f_2_odds': 3.00   # REAL ODDS from screenshot
    },
    # Bantamweight Bout
    {
        'f_1_name': 'Malcolm Wellmaker',
        'f_2_name': 'Ethyn Ewing',  # Note: Ewing, not Haddon
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 1.18,  # REAL ODDS from screenshot
        'f_2_odds': 5.00   # REAL ODDS from screenshot
    },
    # Middleweight Bout
    {
        'f_1_name': 'Kyle Daukaus',
        'f_2_name': 'Gerald Meerschaert',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 1.22,  # REAL ODDS from screenshot
        'f_2_odds': 4.50   # REAL ODDS from screenshot
    },
    # Featherweight Bout
    {
        'f_1_name': 'Pat Sabatini',
        'f_2_name': 'Chepe Mariscal',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 1.80,  # REAL ODDS from screenshot
        'f_2_odds': 2.00   # REAL ODDS from screenshot
    },
    # Women's Strawweight Bout
    {
        'f_1_name': 'Angela Hill',
        'f_2_name': 'Fatima Kline',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 5.00,  # REAL ODDS from screenshot
        'f_2_odds': 1.18   # REAL ODDS from screenshot
    },
    # Middleweight Bout
    {
        'f_1_name': 'Baisangur Susurkaev',
        'f_2_name': 'Eric McConico',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 1.083,  # REAL ODDS from screenshot
        'f_2_odds': 8.00    # REAL ODDS from screenshot
    },
]

def main():
    logger.info("="*80)
    logger.info("UFC 322 MANUAL PREDICTIONS")
    logger.info("="*80)
    
    if len(UFC_322_FIGHTS) == 0:
        logger.info("\n⚠️  No fights defined!")
        logger.info("\nTo use this script:")
        logger.info("1. Edit UFC_322_FIGHTS list above")
        logger.info("2. Add each fight as a dictionary")
        logger.info("3. Fighter names must match dataset exactly")
        logger.info("4. Run the script again")
        logger.info("\nExample:")
        logger.info("""
UFC_322_FIGHTS = [
    {
        'f_1_name': 'Jon Jones',
        'f_2_name': 'Stipe Miocic',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 1.50,
        'f_2_odds': 2.50
    },
]
        """)
        return
    
    # Initialize predictor
    predictor = TransparentPredictor()
    
    # Add manual fights
    try:
        # Track which fights had real odds in input (before imputation)
        fights_with_real_odds = {}
        for fight_dict in UFC_322_FIGHTS:
            key = (fight_dict['f_1_name'], fight_dict['f_2_name'])
            has_real_odds = 'f_1_odds' in fight_dict and 'f_2_odds' in fight_dict
            fights_with_real_odds[key] = has_real_odds
        
        manual_fights = predictor.add_manual_fights(UFC_322_FIGHTS)
        
        # Make predictions
        predictions = []
        
        logger.info("\n" + "="*80)
        logger.info("MAKING PREDICTIONS")
        logger.info("="*80)
        
        for idx, (_, fight) in enumerate(manual_fights.iterrows(), 1):
            f1_name = fight['f_1_name']
            f2_name = fight['f_2_name']
            
            logger.info("\n[{idx}/{len(manual_fights)}] {f1_name} vs {f2_name}")
            
            try:
                pred = predictor.predict_fight(fight)
                
                # Check if odds were REAL (provided in input) or IMPUTED
                fight_key = (f1_name, f2_name)
                odds_are_real = fights_with_real_odds.get(fight_key, False)
                
                # Get odds (may be imputed)
                f1_odds = fight.get('f_1_odds', pd.NA)
                f2_odds = fight.get('f_2_odds', pd.NA)
                
                # Get odds from fight (may be imputed)
                f1_odds = fight.get('f_1_odds', pd.NA)
                f2_odds = fight.get('f_2_odds', pd.NA)
                
                # Determine favorite
                if pd.notna(f1_odds) and pd.notna(f2_odds):
                    favorite = 'f1' if f1_odds < f2_odds else 'f2'
                    favorite_odds = f1_odds if favorite == 'f1' else f2_odds
                    underdog_odds = f2_odds if favorite == 'f1' else f1_odds
                else:
                    favorite = None
                    favorite_odds = pd.NA
                    underdog_odds = pd.NA
                
                # Betting recommendation - only use REAL odds
                recommendation = predictor._get_betting_recommendation(
                    pred, f1_odds, f2_odds, f1_name, f2_name, odds_are_real=odds_are_real
                )
                
                predictions.append({
                    'fight_number': idx,
                    'fighter_1': f1_name,
                    'fighter_2': f2_name,
                    'predicted_winner': f1_name if pred['prediction'] == 1 else f2_name,
                    'prob_f1_win': pred['prob_f1_win'],
                    'prob_f2_win': pred['prob_f2_win'],
                    'confidence': pred['confidence'],
                    'f1_odds': f1_odds,
                    'f2_odds': f2_odds,
                    'favorite': favorite,
                    'favorite_odds': favorite_odds,
                    'underdog_odds': underdog_odds,
                    'recommendation': recommendation['action'],
                    'recommendation_reason': recommendation['reason'],
                    'bet_amount': recommendation.get('bet_amount', None),
                    'expected_value': recommendation.get('expected_value', None),
                })
                
                logger.info("  ✅ Predicted: {predictions[-1]['predicted_winner']}")
                logger.info("     Confidence: {pred['confidence']:.1%}")
                logger.info("     Recommendation: {recommendation['action']}")
                
            except Exception as e:
                logger.info("  ❌ Error: {e}")
                import traceback
                traceback.print_exc()
                predictions.append({
                    'fight_number': idx,
                    'fighter_1': f1_name,
                    'fighter_2': f2_name,
                    'error': str(e)
                })
        
        # Create DataFrame
        predictions_df = pd.DataFrame(predictions)
        
        # Save predictions CSV
        import os
        import src.data.config
        csv_path = f'{config.RESULTS_DIR}/ufc_322_predictions_manual.csv'
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        predictions_df.to_csv(csv_path, index=False)
        logger.info("\n✅ Predictions saved to: {csv_path}")
        
        # Generate full report
        report_path = predictor.generate_full_report(predictions_df)
        
        # Print summary
        logger.info("\n" + "="*80)
        logger.info("PREDICTION SUMMARY")
        logger.info("="*80)
        logger.info(predictions_df[['fight_number', 'fighter_1', 'fighter_2', 'predicted_winner', 
                              'confidence', 'recommendation']].to_string(index=False))
        
        logger.info("\n" + "="*80)
        logger.info("✅ PREDICTIONS COMPLETE")
        logger.info("="*80)
        logger.info("CSV: {csv_path}")
        logger.info("Full Report: {report_path}")
        
    except Exception as e:
        logger.info("\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

