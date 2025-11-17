"""
Script to fix broken imports after reorganization
Fixes src.data.* imports to point to correct locations
"""
import re
import sys
from pathlib import Path
from typing import List, Tuple

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.logger import get_logger
logger = get_logger(__name__)

# Import mappings - fix to use src structure properly
IMPORT_FIXES = [
    # Fix broken src.data imports - add sys.path and use proper imports
    (r'from src\.data\.data_preprocessing import', r'import sys\nfrom pathlib import Path\nsrc_path = Path(__file__).parent.parent.parent / \'src\'\nsys.path.insert(0, str(src_path))\nfrom data.data_preprocessing import'),
    (r'from src\.models\.model_training import', r'from models.model_training import'),
    (r'import src\.data\.config', r'from data import config'),
    (r'from src\.data import src\.data\.config', r'from data import config'),
    (r'from src\.data import config', r'from data import config'),
    # Fix simple imports that were broken
    (r'^from data_preprocessing import', r'import sys\nfrom pathlib import Path\nsrc_path = Path(__file__).parent.parent.parent / \'src\'\nsys.path.insert(0, str(src_path))\nfrom data.data_preprocessing import'),
    (r'^from model_training import', r'from models.model_training import'),
    (r'^import config$', r'from data import config'),
]

def fix_imports_in_file(file_path: Path, dry_run: bool = True) -> Tuple[int, List[str]]:
    """Fix imports in a file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return 0, [f"Error reading {file_path}: {e}"]
    
    original_content = content
    replacements = 0
    errors = []
    
    # Apply fixes
    for pattern, replacement in IMPORT_FIXES:
        matches = re.findall(pattern, content)
        if matches:
            content = re.sub(pattern, replacement, content)
            replacements += len(matches)
    
    # Write back if not dry run
    if not dry_run and content != original_content:
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
        except Exception as e:
            errors.append(f"Error writing {file_path}: {e}")
    
    return replacements, errors

def main():
    """Main execution"""
    dry_run = '--apply' not in sys.argv
    
    logger.info("="*80)
    logger.info("IMPORT FIX SCRIPT")
    logger.info("="*80)
    logger.info(f"Mode: {'DRY RUN' if dry_run else 'APPLYING CHANGES'}")
    print()
    
    root = Path('improved_pipeline')
    python_files = list(root.rglob('*.py'))
    
    total_replacements = 0
    files_modified = []
    
    for py_file in python_files:
        # Skip scripts directory
        if 'scripts' in str(py_file):
            continue
            
        replacements, errors = fix_imports_in_file(py_file, dry_run=dry_run)
        
        if replacements > 0:
            total_replacements += replacements
            files_modified.append((py_file, replacements))
            status = 'Would fix' if dry_run else 'Fixed'
            logger.info(f"{status}: {py_file} ({replacements} replacements)")
        
        if errors:
            for error in errors:
                logger.info(f"  ERROR: {error}")
    
    logger.info("\n" + "="*80)
    logger.info(f"Summary: {total_replacements} import statements {'would be' if dry_run else 'were'} fixed")
    logger.info(f"Files {'to modify' if dry_run else 'modified'}: {len(files_modified)}")
    
    if dry_run:
        logger.info("\nRun with --apply to actually make changes")

if __name__ == '__main__':
    main()
