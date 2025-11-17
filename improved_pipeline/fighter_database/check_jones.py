from fighter_db import FighterDatabase
from utils.logger import get_logger
logger = get_logger(__name__)

db = FighterDatabase('fighters.db')
jones = db.get_fighter('Jon Jones')

if jones:
    logger.info("Jon Jones Record: {jones.wins}-{jones.losses}-{jones.draws} ({jones.total_fights} total fights)")
    logger.info("Win %: {jones.win_pct:.1%}")
    logger.info("\n📊 Finish Statistics:")
    ko_tko_wins = int(jones.ko_tko_wins) if jones.ko_tko_wins else 0
    submission_wins = int(jones.submission_wins) if jones.submission_wins else 0
    decision_wins = int(jones.decision_wins) if jones.decision_wins else 0
    finish_rate = float(jones.finish_rate) if jones.finish_rate else 0.0
    ko_tko_rate = float(jones.ko_tko_rate) if jones.ko_tko_rate else 0.0
    submission_rate = float(jones.submission_rate) if jones.submission_rate else 0.0
    decision_rate = float(jones.decision_rate) if jones.decision_rate else 0.0
    
    logger.info("  Finish Rate: {finish_rate:.1%} ({ko_tko_wins + submission_wins} finishes)")
    logger.info("  KO/TKO Wins: {ko_tko_wins} ({ko_tko_rate:.1%} of wins)")
    logger.info("  Submission Wins: {submission_wins} ({submission_rate:.1%} of wins)")
    logger.info("  Decision Wins: {decision_wins} ({decision_rate:.1%} of wins)")
    logger.info("\n💔 Losses by Method:")
    logger.info("  KO/TKO Losses: {int(jones.ko_tko_losses) if jones.ko_tko_losses else 0}")
    logger.info("  Submission Losses: {int(jones.submission_losses) if jones.submission_losses else 0}")
    logger.info("  Decision Losses: {int(jones.decision_losses) if jones.decision_losses else 0}")
    logger.info("\n⚔️  Combat Stats:")
    logger.info("  Takedowns/15min: {jones.td_avg:.2f}")
    logger.info("  Strikes/min: {jones.slpm:.2f}")
    logger.info("  Strike Accuracy: {jones.str_acc:.1%}")
    logger.info("\n📅 Last fight: {jones.last_fight_date}")
else:
    logger.info("Jon Jones not found")

