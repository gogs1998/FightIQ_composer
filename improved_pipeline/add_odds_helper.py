"""
Helper script to convert American odds to decimal and add to predictions
"""
import re
from utils.logger import get_logger
logger = get_logger(__name__)

def american_to_decimal(american_str):
    """
    Convert American odds to decimal
    
    Examples:
        "+215" -> 3.15
        "-265" -> 1.38
        "+150" -> 2.50
        "-200" -> 1.50
    """
    # Remove + sign and convert to int
    if isinstance(american_str, str):
        american_str = american_str.replace('+', '').strip()
    
    american = int(american_str)
    
    if american > 0:
        # Positive odds: (odds/100) + 1
        decimal = (american / 100) + 1
    else:
        # Negative odds: (100/abs(odds)) + 1
        decimal = (100 / abs(american)) + 1
    
    return round(decimal, 2)


def convert_odds_input(odds_input):
    """
    Convert various odds formats to decimal
    
    Accepts:
        "+215" or "+215" -> 3.15
        "-265" -> 1.38
        "3.15" -> 3.15 (already decimal)
        215 -> 3.15 (if > 100, treat as American)
    """
    if isinstance(odds_input, (int, float)):
        # If > 2, might be American odds
        if odds_input > 100:
            return american_to_decimal(str(int(odds_input)))
        elif odds_input > 2:
            # Could be American or decimal, assume decimal
            return float(odds_input)
        else:
            # Likely decimal
            return float(odds_input)
    
    odds_str = str(odds_input).strip()
    
    # Check if already decimal
    if '.' in odds_str and not odds_str.startswith(('+', '-')):
        try:
            return float(odds_str)
        except (ValueError, TypeError):
            pass
    
    # Try American format
    return american_to_decimal(odds_str)


if __name__ == "__main__":
    logger.info("="*80)
    logger.info("ODDS CONVERTER")
    logger.info("="*80)
    logger.info("\nEnter American odds to convert to decimal:")
    logger.info("Examples: +215, -265, +150, -200")
    logger.info("Or enter 'q' to quit\n")
    
    while True:
        try:
            odds_input = input("Enter odds (or 'q' to quit): ").strip()
            
            if odds_input.lower() == 'q':
                break
            
            if not odds_input:
                continue
            
            decimal = convert_odds_input(odds_input)
            logger.info("  → Decimal: {decimal:.2f}\n")
            
        except Exception as e:
            logger.info("  Error: {e}\n")



