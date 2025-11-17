"""
Script to reorganize project structure
Moves files into proper directories
"""
import shutil
import sys
import os
from pathlib import Path
from typing import Dict, List

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.logger import get_logger
logger = get_logger(__name__)

# New structure mapping
STRUCTURE = {
    'src/': {
        'data/': [
            'data_preprocessing.py',
            'config.py',
        ],
        'models/': [
            'model_training.py',
        ],
        'features/': [
            'add_feature_interactions.py',
            'odds_imputation.py',
        ],
        'evaluation/': [
            'roi_analysis*.py',
            'betting_simulation*.py',
            'backtest*.py',
        ],
        'api/': [
            'fighter_database/',
        ],
    },
    'scripts/': {
        'scraping/': [
            'scrape_*.py',
        ],
        'debugging/': [
            'debug_*.py',
            'check_*.py',
            'verify_*.py',
            'test_*.py',  # Test scripts, not unit tests
        ],
        'analysis/': [
            'analyze_*.py',
            'explain_*.py',
            'find_*.py',
        ],
        'prediction/': [
            'predict_*.py',
        ],
    },
    'tests/': [
        'tests/',
    ],
}

def create_structure():
    """Create new directory structure"""
    for base_dir, subdirs in STRUCTURE.items():
        if isinstance(subdirs, dict):
            Path(base_dir).mkdir(exist_ok=True)
            for subdir in subdirs.keys():
                Path(base_dir + subdir).mkdir(parents=True, exist_ok=True)
        else:
            # Already exists
            pass

def find_files(pattern: str, root: Path = Path('improved_pipeline')) -> List[Path]:
    """Find files matching pattern"""
    files = []
    for file in root.glob(pattern):
        if file.is_file():
            files.append(file)
    return files

def move_files():
    """Move files to new structure"""
    moved = []
    errors = []
    
    root = Path('improved_pipeline')
    
    # Move files according to structure
    for base_dir, subdirs in STRUCTURE.items():
        if isinstance(subdirs, dict):
            for subdir, patterns in subdirs.items():
                for pattern in patterns:
                    files = find_files(pattern, root)
                    for file in files:
                        dest = Path(base_dir + subdir) / file.name
                        try:
                            dest.parent.mkdir(parents=True, exist_ok=True)
                            shutil.move(str(file), str(dest))
                            moved.append((file, dest))
                            logger.info(f"Moved: {file} -> {dest}")
                        except Exception as e:
                            errors.append(f"Error moving {file}: {e}")
    
    return moved, errors

def main():
    """Main execution"""
    logger.info("="*80)
    logger.info("PROJECT REORGANIZATION")
    logger.info("="*80)
    logger.info("\nThis will:")
    logger.info("1. Create new directory structure")
    logger.info("2. Move files to appropriate locations")
    logger.info("\n⚠️  WARNING: This will move files. Make sure you have backups!")
    
    import sys
    # Auto-approve if --yes flag is passed
    if '--yes' in sys.argv or '--apply' in sys.argv:
        response = 'yes'
    else:
        response = input("\nContinue? (yes/no): ").strip().lower()
    
    if response != 'yes':
        logger.info("Cancelled.")
        return
    
    logger.info("\nCreating structure...")
    create_structure()
    
    logger.info("\nMoving files...")
    moved, errors = move_files()
    
    logger.info("\n" + "="*80)
    logger.info("Moved {len(moved)} files")
    if errors:
        logger.info("Errors: {len(errors)}")
        for error in errors:
            logger.info("  {error}")

if __name__ == '__main__':
    main()

