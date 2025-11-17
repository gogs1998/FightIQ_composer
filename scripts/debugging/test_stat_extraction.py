"""
Unit tests for fighter stat extraction
Run this before making predictions to ensure correctness
"""
import pandas as pd
import src.data.config
from predict_ufc_322 import TransparentPredictor

def test_stat_extraction():
    """Test that stats are extracted correctly"""
    
    print("="*80)
    print("TESTING STAT EXTRACTION")
    print("="*80)
    
    # Known test cases
    test_cases = [
        {
            'name': 'JDM vs Makhachev',
            'fight': {
                'f_1_name': 'Jack Della Maddalena',
                'f_2_name': 'Islam Makhachev',
                'event_date': '2025-11-15',
                'event_name': 'UFC 322',
            },
            'expected': {
                'f1_td_avg': 0.21,  # JDM is a boxer, low takedowns
                'f1_total_fights': 19,
                'f2_td_avg': 3.19,  # Makhachev is a grappler
                'f2_total_fights': 27,
            }
        },
        {
            'name': 'Bo Nickal vs Vieira',
            'fight': {
                'f_1_name': 'Bo Nickal',
                'f_2_name': 'Rodolfo Vieira',
                'event_date': '2025-11-15',
                'event_name': 'UFC 322',
            },
            'expected': {
                'f1_td_avg': 3.61,  # Nickal is a wrestler
                'f1_total_fights': 7,  # Nickal is newer
                'f2_td_avg': 4.18,  # Vieira is a grappler
                'f2_total_fights': 12,
            }
        }
    ]
    
    predictor = TransparentPredictor()
    all_passed = True
    
    for test_case in test_cases:
        print(f"\nTest: {test_case['name']}")
        print("-"*80)
        
        fight = test_case['fight']
        expected = test_case['expected']
        
        # Get manual fight
        manual_fights = predictor.add_manual_fights([fight])
        if len(manual_fights) == 0:
            print("  ❌ FAILED: Could not create manual fight")
            all_passed = False
            continue
        
        manual_fight = manual_fights.iloc[0]
        
        # Extract stats
        f1_td = manual_fight['f_1_fighter_TD_Avg']
        f1_fights = manual_fight['f_1_fighter_w'] + manual_fight['f_1_fighter_l'] + manual_fight['f_1_fighter_d']
        
        f2_td = manual_fight['f_2_fighter_TD_Avg']
        f2_fights = manual_fight['f_2_fighter_w'] + manual_fight['f_2_fighter_l'] + manual_fight['f_2_fighter_d']
        
        # Check
        passed = True
        if abs(f1_td - expected['f1_td_avg']) > 0.01:
            print(f"  ❌ F1 TD_Avg: expected {expected['f1_td_avg']}, got {f1_td}")
            passed = False
        else:
            print(f"  ✅ F1 TD_Avg: {f1_td} (expected {expected['f1_td_avg']})")
        
        if f1_fights != expected['f1_total_fights']:
            print(f"  ❌ F1 Total Fights: expected {expected['f1_total_fights']}, got {f1_fights}")
            passed = False
        else:
            print(f"  ✅ F1 Total Fights: {f1_fights} (expected {expected['f1_total_fights']})")
        
        if abs(f2_td - expected['f2_td_avg']) > 0.01:
            print(f"  ❌ F2 TD_Avg: expected {expected['f2_td_avg']}, got {f2_td}")
            passed = False
        else:
            print(f"  ✅ F2 TD_Avg: {f2_td} (expected {expected['f2_td_avg']})")
        
        if f2_fights != expected['f2_total_fights']:
            print(f"  ❌ F2 Total Fights: expected {expected['f2_total_fights']}, got {f2_fights}")
            passed = False
        else:
            print(f"  ✅ F2 Total Fights: {f2_fights} (expected {expected['f2_total_fights']})")
        
        if not passed:
            all_passed = False
    
    print("\n" + "="*80)
    if all_passed:
        print("✅ ALL TESTS PASSED")
    else:
        print("❌ SOME TESTS FAILED")
    print("="*80)
    
    return all_passed

if __name__ == '__main__':
    test_stat_extraction()



