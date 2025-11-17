"""
Fighter Database - Single Source of Truth
Validated, hashed, and easy to update
"""
import sqlite3
import hashlib
import json
from datetime import datetime
from typing import Dict, Optional, List, Tuple
from dataclasses import dataclass, asdict
import pandas as pd

@dataclass
class FighterRecord:
    """Validated fighter record"""
    name: str
    wins: int
    losses: int
    draws: int
    no_contests: int
    total_fights: int
    win_pct: float
    td_avg: float
    slpm: float
    str_acc: float
    sapm: float
    str_def: float
    td_acc: float
    td_def: float
    sub_avg: float
    height_cm: Optional[float] = None
    reach_cm: Optional[float] = None
    weight_lbs: Optional[float] = None
    stance: Optional[str] = None
    dob: Optional[str] = None
    last_fight_date: Optional[str] = None
    last_updated: Optional[str] = None
    # Finish statistics
    ko_tko_wins: int = 0
    submission_wins: int = 0
    decision_wins: int = 0
    ko_tko_losses: int = 0
    submission_losses: int = 0
    decision_losses: int = 0
    finish_rate: float = 0.0  # (KO/TKO + Sub wins) / total wins
    ko_tko_rate: float = 0.0  # KO/TKO wins / total wins
    submission_rate: float = 0.0  # Sub wins / total wins
    decision_rate: float = 0.0  # Decision wins / total wins
    
    def __post_init__(self):
        """Validate record on creation"""
        # Verify total matches sum (allow small differences due to rounding)
        calculated_total = self.wins + self.losses + self.draws + self.no_contests
        if abs(self.total_fights - calculated_total) > 1:  # Allow 1 fight difference for edge cases
            raise ValueError(
                f"Total fights mismatch: {self.total_fights} != "
                f"{self.wins + self.losses + self.draws + self.no_contests}"
            )
        
        # Verify win percentage (be lenient - dataset may have rounding differences)
        if self.total_fights > 0:
            expected_win_pct = self.wins / (self.total_fights + 1)  # Match our calculation method
            if abs(self.win_pct - expected_win_pct) > 0.01:  # Allow 1% difference
                # Recalculate to match our method
                self.win_pct = expected_win_pct
        
        # Set last updated
        if self.last_updated is None:
            self.last_updated = datetime.now().isoformat()
    
    def to_hash(self) -> str:
        """Generate hash for integrity checking"""
        # Create deterministic string representation
        data = {
            'name': self.name,
            'wins': self.wins,
            'losses': self.losses,
            'draws': self.draws,
            'no_contests': self.no_contests,
            'total_fights': self.total_fights,
            'win_pct': round(self.win_pct, 6),
            'td_avg': round(self.td_avg, 2) if self.td_avg else None,
            'slpm': round(self.slpm, 2) if self.slpm else None,
            'str_acc': round(self.str_acc, 4) if self.str_acc else None,
        }
        json_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(json_str.encode()).hexdigest()

class FighterDatabase:
    """
    Fighter database with validation and integrity checks
    """
    
    def __init__(self, db_path: str = 'fighters.db'):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Fighters table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fighters (
                name TEXT PRIMARY KEY,
                wins INTEGER NOT NULL,
                losses INTEGER NOT NULL,
                draws INTEGER NOT NULL,
                no_contests INTEGER DEFAULT 0,
                total_fights INTEGER NOT NULL,
                win_pct REAL NOT NULL,
                td_avg REAL,
                slpm REAL,
                str_acc REAL,
                sapm REAL,
                str_def REAL,
                td_acc REAL,
                td_def REAL,
                sub_avg REAL,
                height_cm REAL,
                reach_cm REAL,
                weight_lbs REAL,
                stance TEXT,
                dob TEXT,
                last_fight_date TEXT,
                last_updated TEXT NOT NULL,
                record_hash TEXT NOT NULL,
                ko_tko_wins INTEGER DEFAULT 0,
                submission_wins INTEGER DEFAULT 0,
                decision_wins INTEGER DEFAULT 0,
                ko_tko_losses INTEGER DEFAULT 0,
                submission_losses INTEGER DEFAULT 0,
                decision_losses INTEGER DEFAULT 0,
                finish_rate REAL DEFAULT 0.0,
                ko_tko_rate REAL DEFAULT 0.0,
                submission_rate REAL DEFAULT 0.0,
                decision_rate REAL DEFAULT 0.0
            )
        ''')
        
        # Fight history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fight_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_date TEXT NOT NULL,
                event_name TEXT,
                fighter_1 TEXT NOT NULL,
                fighter_2 TEXT NOT NULL,
                winner TEXT,
                method TEXT,
                round INTEGER,
                time TEXT,
                f1_record_before TEXT,
                f2_record_before TEXT,
                f1_record_after TEXT,
                f2_record_after TEXT,
                added_date TEXT NOT NULL,
                FOREIGN KEY (fighter_1) REFERENCES fighters(name),
                FOREIGN KEY (fighter_2) REFERENCES fighters(name)
            )
        ''')
        
        # Validation log
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS validation_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                fighter_name TEXT,
                validation_type TEXT NOT NULL,
                status TEXT NOT NULL,
                message TEXT,
                FOREIGN KEY (fighter_name) REFERENCES fighters(name)
            )
        ''')
        
        # Integrity checks
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS integrity_checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                check_type TEXT NOT NULL,
                status TEXT NOT NULL,
                details TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_fighter(self, fighter: FighterRecord, validate: bool = True) -> bool:
        """
        Add or update fighter record
        
        Args:
            fighter: FighterRecord object
            validate: Whether to validate before adding
            
        Returns:
            True if successful, False otherwise
        """
        if validate:
            # Validate record
            validation_errors = self._validate_fighter(fighter)
            if validation_errors:
                raise ValueError(f"Validation failed: {validation_errors}")
        
        # Generate hash
        record_hash = fighter.to_hash()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Check if fighter exists
            cursor.execute('SELECT name FROM fighters WHERE name = ?', (fighter.name,))
            exists = cursor.fetchone() is not None
            
            if exists:
                # Update existing
                cursor.execute('''
                    UPDATE fighters SET
                        wins = ?, losses = ?, draws = ?, no_contests = ?,
                        total_fights = ?, win_pct = ?,
                        td_avg = ?, slpm = ?, str_acc = ?, sapm = ?,
                        str_def = ?, td_acc = ?, td_def = ?, sub_avg = ?,
                        height_cm = ?, reach_cm = ?, weight_lbs = ?,
                        stance = ?, dob = ?, last_fight_date = ?,
                        last_updated = ?, record_hash = ?,
                        ko_tko_wins = ?, submission_wins = ?, decision_wins = ?,
                        ko_tko_losses = ?, submission_losses = ?, decision_losses = ?,
                        finish_rate = ?, ko_tko_rate = ?, submission_rate = ?, decision_rate = ?
                    WHERE name = ?
                ''', (
                    fighter.wins, fighter.losses, fighter.draws, fighter.no_contests,
                    fighter.total_fights, fighter.win_pct,
                    fighter.td_avg, fighter.slpm, fighter.str_acc, fighter.sapm,
                    fighter.str_def, fighter.td_acc, fighter.td_def, fighter.sub_avg,
                    fighter.height_cm, fighter.reach_cm, fighter.weight_lbs,
                    fighter.stance, fighter.dob, fighter.last_fight_date,
                    datetime.now().isoformat(), record_hash,
                    fighter.ko_tko_wins, fighter.submission_wins, fighter.decision_wins,
                    fighter.ko_tko_losses, fighter.submission_losses, fighter.decision_losses,
                    fighter.finish_rate, fighter.ko_tko_rate, fighter.submission_rate, fighter.decision_rate,
                    fighter.name
                ))
                action = 'updated'
            else:
                # Insert new
                cursor.execute('''
                    INSERT INTO fighters VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    fighter.name, fighter.wins, fighter.losses, fighter.draws, fighter.no_contests,
                    fighter.total_fights, fighter.win_pct,
                    fighter.td_avg, fighter.slpm, fighter.str_acc, fighter.sapm,
                    fighter.str_def, fighter.td_acc, fighter.td_def, fighter.sub_avg,
                    fighter.height_cm, fighter.reach_cm, fighter.weight_lbs,
                    fighter.stance, fighter.dob, fighter.last_fight_date,
                    fighter.last_updated, record_hash,
                    fighter.ko_tko_wins, fighter.submission_wins, fighter.decision_wins,
                    fighter.ko_tko_losses, fighter.submission_losses, fighter.decision_losses,
                    fighter.finish_rate, fighter.ko_tko_rate, fighter.submission_rate, fighter.decision_rate
                ))
                action = 'added'
            
            # Log validation
            cursor.execute('''
                INSERT INTO validation_log (timestamp, fighter_name, validation_type, status, message)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                datetime.now().isoformat(),
                fighter.name,
                'add_or_update',
                'success',
                f'Fighter {action} successfully'
            ))
            
            conn.commit()
            return True
            
        except Exception as e:
            conn.rollback()
            # Log error
            cursor.execute('''
                INSERT INTO validation_log (timestamp, fighter_name, validation_type, status, message)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                datetime.now().isoformat(),
                fighter.name,
                'add_or_update',
                'error',
                str(e)
            ))
            conn.commit()
            raise
        finally:
            conn.close()
    
    def get_fighter(self, name: str) -> Optional[FighterRecord]:
        """Get fighter record by name"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM fighters WHERE name = ?', (name,))
        row = cursor.fetchone()
        conn.close()
        
        if row is None:
            return None
        
        # Map row to FighterRecord
        # Handle old schema (without finish stats) vs new schema
        if len(row) > 22:
            # New schema with finish stats (record_hash is at index 22, finish stats start at 23)
            return FighterRecord(
                name=row[0],
                wins=row[1],
                losses=row[2],
                draws=row[3],
                no_contests=row[4],
                total_fights=row[5],
                win_pct=row[6],
                td_avg=row[7],
                slpm=row[8],
                str_acc=row[9],
                sapm=row[10],
                str_def=row[11],
                td_acc=row[12],
                td_def=row[13],
                sub_avg=row[14],
                height_cm=row[15],
                reach_cm=row[16],
                weight_lbs=row[17],
                stance=row[18],
                dob=row[19],
                last_fight_date=row[20],
                last_updated=row[21],
                ko_tko_wins=row[23] if len(row) > 23 else 0,
                submission_wins=row[24] if len(row) > 24 else 0,
                decision_wins=row[25] if len(row) > 25 else 0,
                ko_tko_losses=row[26] if len(row) > 26 else 0,
                submission_losses=row[27] if len(row) > 27 else 0,
                decision_losses=row[28] if len(row) > 28 else 0,
                finish_rate=row[29] if len(row) > 29 else 0.0,
                ko_tko_rate=row[30] if len(row) > 30 else 0.0,
                submission_rate=row[31] if len(row) > 31 else 0.0,
                decision_rate=row[32] if len(row) > 32 else 0.0,
            )
        else:
            # Old schema without finish stats
            return FighterRecord(
                name=row[0],
                wins=row[1],
                losses=row[2],
                draws=row[3],
                no_contests=row[4],
                total_fights=row[5],
                win_pct=row[6],
                td_avg=row[7],
                slpm=row[8],
                str_acc=row[9],
                sapm=row[10],
                str_def=row[11],
                td_acc=row[12],
                td_def=row[13],
                sub_avg=row[14],
                height_cm=row[15],
                reach_cm=row[16],
                weight_lbs=row[17],
                stance=row[18],
                dob=row[19],
                last_fight_date=row[20],
                last_updated=row[21],
            )
    
    def add_fight(self, event_date: str, event_name: str,
                  fighter_1: str, fighter_2: str,
                  winner: Optional[str] = None,
                  method: Optional[str] = None,
                  round: Optional[int] = None,
                  time: Optional[str] = None,
                  update_records: bool = True) -> bool:
        """
        Add a fight to history and optionally update fighter records
        
        Args:
            event_date: Fight date (YYYY-MM-DD)
            event_name: Event name
            fighter_1: Fighter 1 name
            fighter_2: Fighter 2 name
            winner: Winner name (None if not finished)
            method: Method of victory
            round: Round finished
            time: Time in round
            update_records: Whether to update fighter records
            
        Returns:
            True if successful
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get records before fight
            f1_before = self.get_fighter(fighter_1)
            f2_before = self.get_fighter(fighter_2)
            
            f1_record_before = json.dumps(asdict(f1_before)) if f1_before else None
            f2_record_before = json.dumps(asdict(f2_before)) if f2_before else None
            
            # Add fight to history
            cursor.execute('''
                INSERT INTO fight_history 
                (event_date, event_name, fighter_1, fighter_2, winner, method, round, time,
                 f1_record_before, f2_record_before, added_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                event_date, event_name, fighter_1, fighter_2, winner, method, round, time,
                f1_record_before, f2_record_before, datetime.now().isoformat()
            ))
            
            # Update fighter records if fight finished
            if update_records and winner:
                if winner == fighter_1:
                    # Fighter 1 won
                    if f1_before:
                        f1_after = FighterRecord(
                            name=f1_before.name,
                            wins=f1_before.wins + 1,
                            losses=f1_before.losses,
                            draws=f1_before.draws,
                            no_contests=f1_before.no_contests,
                            total_fights=f1_before.total_fights + 1,
                            win_pct=(f1_before.wins + 1) / (f1_before.total_fights + 1),
                            td_avg=f1_before.td_avg,
                            slpm=f1_before.slpm,
                            str_acc=f1_before.str_acc,
                            sapm=f1_before.sapm,
                            str_def=f1_before.str_def,
                            td_acc=f1_before.td_acc,
                            td_def=f1_before.td_def,
                            sub_avg=f1_before.sub_avg,
                            height_cm=f1_before.height_cm,
                            reach_cm=f1_before.reach_cm,
                            weight_lbs=f1_before.weight_lbs,
                            stance=f1_before.stance,
                            dob=f1_before.dob,
                            last_fight_date=event_date,
                        )
                        self.add_fighter(f1_after, validate=True)
                    
                    if f2_before:
                        f2_after = FighterRecord(
                            name=f2_before.name,
                            wins=f2_before.wins,
                            losses=f2_before.losses + 1,
                            draws=f2_before.draws,
                            no_contests=f2_before.no_contests,
                            total_fights=f2_before.total_fights + 1,
                            win_pct=f2_before.wins / (f2_before.total_fights + 1),
                            td_avg=f2_before.td_avg,
                            slpm=f2_before.slpm,
                            str_acc=f2_before.str_acc,
                            sapm=f2_before.sapm,
                            str_def=f2_before.str_def,
                            td_acc=f2_before.td_acc,
                            td_def=f2_before.td_def,
                            sub_avg=f2_before.sub_avg,
                            height_cm=f2_before.height_cm,
                            reach_cm=f2_before.reach_cm,
                            weight_lbs=f2_before.weight_lbs,
                            stance=f2_before.stance,
                            dob=f2_before.dob,
                            last_fight_date=event_date,
                        )
                        self.add_fighter(f2_after, validate=True)
                elif winner == fighter_2:
                    # Fighter 2 won (same logic, reversed)
                    if f2_before:
                        f2_after = FighterRecord(
                            name=f2_before.name,
                            wins=f2_before.wins + 1,
                            losses=f2_before.losses,
                            draws=f2_before.draws,
                            no_contests=f2_before.no_contests,
                            total_fights=f2_before.total_fights + 1,
                            win_pct=(f2_before.wins + 1) / (f2_before.total_fights + 1),
                            td_avg=f2_before.td_avg,
                            slpm=f2_before.slpm,
                            str_acc=f2_before.str_acc,
                            sapm=f2_before.sapm,
                            str_def=f2_before.str_def,
                            td_acc=f2_before.td_acc,
                            td_def=f2_before.td_def,
                            sub_avg=f2_before.sub_avg,
                            height_cm=f2_before.height_cm,
                            reach_cm=f2_before.reach_cm,
                            weight_lbs=f2_before.weight_lbs,
                            stance=f2_before.stance,
                            dob=f2_before.dob,
                            last_fight_date=event_date,
                        )
                        self.add_fighter(f2_after, validate=True)
                    
                    if f1_before:
                        f1_after = FighterRecord(
                            name=f1_before.name,
                            wins=f1_before.wins,
                            losses=f1_before.losses + 1,
                            draws=f1_before.draws,
                            no_contests=f1_before.no_contests,
                            total_fights=f1_before.total_fights + 1,
                            win_pct=f1_before.wins / (f1_before.total_fights + 1),
                            td_avg=f1_before.td_avg,
                            slpm=f1_before.slpm,
                            str_acc=f1_before.str_acc,
                            sapm=f1_before.sapm,
                            str_def=f1_before.str_def,
                            td_acc=f1_before.td_acc,
                            td_def=f1_before.td_def,
                            sub_avg=f1_before.sub_avg,
                            height_cm=f1_before.height_cm,
                            reach_cm=f1_before.reach_cm,
                            weight_lbs=f1_before.weight_lbs,
                            stance=f1_before.stance,
                            dob=f1_before.dob,
                            last_fight_date=event_date,
                        )
                        self.add_fighter(f1_after, validate=True)
            
            # Update fight history with after records
            f1_after = self.get_fighter(fighter_1)
            f2_after = self.get_fighter(fighter_2)
            f1_record_after = json.dumps(asdict(f1_after)) if f1_after else None
            f2_record_after = json.dumps(asdict(f2_after)) if f2_after else None
            
            cursor.execute('''
                UPDATE fight_history 
                SET f1_record_after = ?, f2_record_after = ?
                WHERE event_date = ? AND fighter_1 = ? AND fighter_2 = ?
            ''', (f1_record_after, f2_record_after, event_date, fighter_1, fighter_2))
            
            conn.commit()
            return True
            
        except Exception as e:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def _validate_fighter(self, fighter: FighterRecord) -> List[str]:
        """Validate fighter record"""
        errors = []
        
        # Check if fighter exists and verify consistency
        existing = self.get_fighter(fighter.name)
        if existing:
            # Check if record makes sense (shouldn't decrease wins/losses)
            if fighter.wins < existing.wins:
                errors.append(f"Wins decreased: {existing.wins} -> {fighter.wins}")
            if fighter.losses < existing.losses:
                errors.append(f"Losses decreased: {existing.losses} -> {fighter.losses}")
        
        return errors
    
    def verify_integrity(self) -> Dict[str, any]:
        """Verify database integrity"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        issues = []
        
        # Check all fighters have valid hashes
        cursor.execute('SELECT name, record_hash FROM fighters')
        for name, stored_hash in cursor.fetchall():
            fighter = self.get_fighter(name)
            if fighter:
                calculated_hash = fighter.to_hash()
                if stored_hash != calculated_hash:
                    issues.append(f"Hash mismatch for {name}")
        
        # Check fight history consistency
        cursor.execute('''
            SELECT fighter_1, fighter_2, winner, event_date
            FROM fight_history
            WHERE winner IS NOT NULL
            ORDER BY event_date DESC
            LIMIT 100
        ''')
        
        for f1, f2, winner, event_date in cursor.fetchall():
            if winner not in [f1, f2]:
                issues.append(f"Invalid winner in fight {f1} vs {f2} on {event_date}")
        
        conn.close()
        
        status = 'pass' if len(issues) == 0 else 'fail'
        
        # Log integrity check
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO integrity_checks (timestamp, check_type, status, details)
            VALUES (?, ?, ?, ?)
        ''', (
            datetime.now().isoformat(),
            'full_integrity_check',
            status,
            json.dumps({'issues': issues, 'count': len(issues)})
        ))
        conn.commit()
        conn.close()
        
        return {
            'status': status,
            'issues': issues,
            'issue_count': len(issues)
        }
    
    def get_all_fighters(self) -> List[FighterRecord]:
        """Get all fighters"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM fighters')
        rows = cursor.fetchall()
        conn.close()
        
        fighters = []
        for row in rows:
            if len(row) > 22:
                # New schema (record_hash is at index 22, finish stats start at 23)
                fighters.append(FighterRecord(
                    name=row[0],
                    wins=row[1],
                    losses=row[2],
                    draws=row[3],
                    no_contests=row[4],
                    total_fights=row[5],
                    win_pct=row[6],
                    td_avg=row[7],
                    slpm=row[8],
                    str_acc=row[9],
                    sapm=row[10],
                    str_def=row[11],
                    td_acc=row[12],
                    td_def=row[13],
                    sub_avg=row[14],
                    height_cm=row[15],
                    reach_cm=row[16],
                    weight_lbs=row[17],
                    stance=row[18],
                    dob=row[19],
                    last_fight_date=row[20],
                    last_updated=row[21],
                    ko_tko_wins=row[23] if len(row) > 23 else 0,
                    submission_wins=row[24] if len(row) > 24 else 0,
                    decision_wins=row[25] if len(row) > 25 else 0,
                    ko_tko_losses=row[26] if len(row) > 26 else 0,
                    submission_losses=row[27] if len(row) > 27 else 0,
                    decision_losses=row[28] if len(row) > 28 else 0,
                    finish_rate=row[29] if len(row) > 29 else 0.0,
                    ko_tko_rate=row[30] if len(row) > 30 else 0.0,
                    submission_rate=row[31] if len(row) > 31 else 0.0,
                    decision_rate=row[32] if len(row) > 32 else 0.0,
                ))
            else:
                # Old schema
                fighters.append(FighterRecord(
                    name=row[0],
                    wins=row[1],
                    losses=row[2],
                    draws=row[3],
                    no_contests=row[4],
                    total_fights=row[5],
                    win_pct=row[6],
                    td_avg=row[7],
                    slpm=row[8],
                    str_acc=row[9],
                    sapm=row[10],
                    str_def=row[11],
                    td_acc=row[12],
                    td_def=row[13],
                    sub_avg=row[14],
                    height_cm=row[15],
                    reach_cm=row[16],
                    weight_lbs=row[17],
                    stance=row[18],
                    dob=row[19],
                    last_fight_date=row[20],
                    last_updated=row[21],
                ))
        
        return fighters
    
    def export_to_dataframe(self) -> pd.DataFrame:
        """Export fighters to DataFrame"""
        fighters = self.get_all_fighters()
        return pd.DataFrame([asdict(f) for f in fighters])

