import pandas as pd
import src.data.config
from predict_ufc_322 import TransparentPredictor

predictor = TransparentPredictor()
test_fight = [{
    'f_1_name': 'Jack Della Maddalena',
    'f_2_name': 'Islam Makhachev',
    'event_date': '2025-11-15',
    'event_name': 'UFC 322',
    'f_1_odds': 3.40,
    'f_2_odds': 1.33
}]

manual = predictor.add_manual_fights(test_fight)
print('After fix:')
print(f"f_1_fighter_TD_Avg (JDM): {manual.iloc[0]['f_1_fighter_TD_Avg']}")
print(f"f_2_fighter_TD_Avg (Makhachev): {manual.iloc[0]['f_2_fighter_TD_Avg']}")
print(f"f_1 total fights (JDM): {manual.iloc[0]['f_1_fighter_w'] + manual.iloc[0]['f_1_fighter_l'] + manual.iloc[0]['f_1_fighter_d']}")
print(f"f_2 total fights (Makhachev): {manual.iloc[0]['f_2_fighter_w'] + manual.iloc[0]['f_2_fighter_l'] + manual.iloc[0]['f_2_fighter_d']}")

# Test Bo Nickal
test_fight2 = [{
    'f_1_name': 'Bo Nickal',
    'f_2_name': 'Rodolfo Vieira',
    'event_date': '2025-11-15',
    'event_name': 'UFC 322',
    'f_1_odds': 1.40,
    'f_2_odds': 3.00
}]

manual2 = predictor.add_manual_fights(test_fight2)
print('\nBo Nickal vs Vieira:')
print(f"f_1 total fights (Nickal): {manual2.iloc[0]['f_1_fighter_w'] + manual2.iloc[0]['f_1_fighter_l'] + manual2.iloc[0]['f_1_fighter_d']}")
print(f"f_2 total fights (Vieira): {manual2.iloc[0]['f_2_fighter_w'] + manual2.iloc[0]['f_2_fighter_l'] + manual2.iloc[0]['f_2_fighter_d']}")



