"""
Script to identify and remove duplicate files
Keeps canonical versions, archives or deletes duplicates
"""
import os
import sys
import shutil
from pathlib import Path
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.logger import get_logger
logger = get_logger(__name__)

# Files to keep (canonical versions)
CANONICAL_FILES = {
    'main_pipeline': 'improved_pipeline/main_pipeline.py',
    'data_preprocessing': 'improved_pipeline/data_preprocessing.py',
    'model_training': 'improved_pipeline/model_training.py',
}

# Duplicate patterns to remove
DUPLICATE_PATTERNS = [
    '*_fast.py',
    '*_ultimate.py',
    '*_optimized.py',
    '*_enhanced.py',
    '*_70percent.py',
    '*_final.py',
    '*_improved.py',
]

def find_duplicates():
    """Find duplicate files"""
    root = Path('.')
    duplicates = []
    
    # Find main_pipeline variants
    for pattern in ['main_pipeline*.py']:
        for file in root.glob(pattern):
            if file.name != 'main_pipeline.py' and str(file) != CANONICAL_FILES['main_pipeline']:
                duplicates.append(file)
    
    # Find data_preprocessing variants
    for file in root.glob('data_preprocessing*.py'):
        if file.name != 'data_preprocessing.py' and str(file) != CANONICAL_FILES['data_preprocessing']:
            duplicates.append(file)
    
    # Find model_training variants
    for file in root.glob('model_training*.py'):
        if file.name != 'model_training.py' and str(file) != CANONICAL_FILES['model_training']:
            duplicates.append(file)
    
    return duplicates

def archive_duplicates(duplicates, archive_dir='archived_duplicates'):
    """Move duplicates to archive directory"""
    archive_path = Path(archive_dir)
    archive_path.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    archive_subdir = archive_path / timestamp
    archive_subdir.mkdir(exist_ok=True)
    
    archived = []
    for dup in duplicates:
        if dup.exists():
            dest = archive_subdir / dup.name
            shutil.move(str(dup), str(dest))
            archived.append(dup)
            logger.info(f"Archived: {dup} -> {dest}")
    
    return archived

def main():
    """Main execution"""
    logger.info("="*80)
    logger.info("DUPLICATE FILE REMOVAL")
    logger.info("="*80)
    
    duplicates = find_duplicates()
    
    if not duplicates:
        logger.info("\n✅ No duplicates found!")
        return
    
    logger.info(f"\nFound {len(duplicates)} duplicate files:")
    for dup in duplicates:
        logger.info(f"  - {dup}")
    
    logger.info("\nCanonical files to keep:")
    for name, path in CANONICAL_FILES.items():
        logger.info(f"  - {name}: {path}")
    
    import sys
    # Auto-approve if --yes flag is passed
    if '--yes' in sys.argv or '--apply' in sys.argv:
        response = 'yes'
    else:
        response = input("\nArchive these duplicates? (yes/no): ").strip().lower()
    
    if response == 'yes':
        archived = archive_duplicates(duplicates)
        logger.info(f"\n✅ Archived {len(archived)} files to archived_duplicates/")
    else:
        logger.info("\n❌ Cancelled. No files removed.")

if __name__ == '__main__':
    main()

