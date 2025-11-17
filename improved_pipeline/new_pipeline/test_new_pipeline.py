"""
Test the new safe pipeline
"""
from safe_predictor import SafePredictor

def test_jdm_vs_makhachev():
    """Test the fight that exposed the bug"""
    print("="*80)
    print("TESTING NEW PIPELINE")
    print("="*80)
    
    predictor = SafePredictor()
    
    fight = {
        'f_1_name': 'Jack Della Maddalena',
        'f_2_name': 'Islam Makhachev',
        'event_date': '2025-11-15',
        'event_name': 'UFC 322',
        'f_1_odds': 3.40,
        'f_2_odds': 1.33,
    }
    
    print("\n" + "="*80)
    print("TEST: JDM vs Makhachev (The Bug Fight)")
    print("="*80)
    
    result = predictor.predict_fight(
        f1_name=fight['f_1_name'],
        f2_name=fight['f_2_name'],
        event_date=fight['event_date'],
        event_name=fight['event_name'],
        f1_odds=fight.get('f_1_odds'),
        f2_odds=fight.get('f_2_odds'),
    )
    
    print("\n" + "="*80)
    print("RESULTS")
    print("="*80)
    print(f"Predicted Winner: {result['predicted_winner']}")
    print(f"Confidence: {result['confidence']:.1%}")
    print(f"\nFighter 1 Stats ({result['f1_stats'].name}):")
    print(f"  Total Fights: {result['f1_stats'].total_fights}")
    print(f"  Takedowns/15min: {result['f1_stats'].td_avg:.2f}")
    print(f"  Win %: {result['f1_stats'].win_pct:.1%}")
    print(f"\nFighter 2 Stats ({result['f2_stats'].name}):")
    print(f"  Total Fights: {result['f2_stats'].total_fights}")
    print(f"  Takedowns/15min: {result['f2_stats'].td_avg:.2f}")
    print(f"  Win %: {result['f2_stats'].win_pct:.1%}")
    
    # Verify stats are correct
    assert result['f1_stats'].name == 'Jack Della Maddalena'
    assert result['f1_stats'].td_avg == 0.21, f"Expected 0.21, got {result['f1_stats'].td_avg}"
    assert result['f1_stats'].total_fights == 19, f"Expected 19, got {result['f1_stats'].total_fights}"
    
    assert result['f2_stats'].name == 'Islam Makhachev'
    assert result['f2_stats'].td_avg == 3.19, f"Expected 3.19, got {result['f2_stats'].td_avg}"
    assert result['f2_stats'].total_fights == 27, f"Expected 27, got {result['f2_stats'].total_fights}"
    
    print("\n✅ ALL VALIDATIONS PASSED - Stats are correct!")
    
    return result

if __name__ == '__main__':
    test_jdm_vs_makhachev()

