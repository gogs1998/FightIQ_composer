"""
Script to migrate print() statements to logging
Scans files and suggests/replaces print() with logger calls
"""
import re
import os
import sys
from pathlib import Path
from typing import List, Tuple

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.logger import get_logger
logger = get_logger(__name__)

# Files to skip (tests, scripts, etc.)
SKIP_PATTERNS = [
    'test_',
    'tests/',
    'scripts/',
    '__pycache__',
    '.pyc',
]

# Print patterns to replace
PRINT_PATTERNS = [
    (r'print\(f?"([^"]+)"\)', r'logger.info("\1")'),
    (r"print\(f?'([^']+)'\)", r"logger.info('\1')"),
    (r'print\("([^"]+)"\)', r'logger.info("\1")'),
    (r"print\('([^']+)'\)", r"logger.info('\1')"),
    (r'print\(([^)]+)\)', r'logger.info(\1)'),  # Generic
]

def should_skip_file(file_path: Path) -> bool:
    """Check if file should be skipped"""
    path_str = str(file_path)
    return any(pattern in path_str for pattern in SKIP_PATTERNS)

def add_logger_import(content: str) -> str:
    """Add logger import if not present"""
    if 'from utils.logger import' in content or 'import logging' in content:
        return content
    
    # Find first import line
    lines = content.split('\n')
    import_idx = None
    
    for i, line in enumerate(lines):
        if line.startswith('import ') or line.startswith('from '):
            import_idx = i
            break
    
    if import_idx is not None:
        # Insert logger import after other imports
        lines.insert(import_idx + 1, 'from utils.logger import get_logger')
        lines.insert(import_idx + 2, 'logger = get_logger(__name__)')
    else:
        # No imports, add at top
        lines.insert(0, 'from utils.logger import get_logger')
        lines.insert(1, 'logger = get_logger(__name__)')
    
    return '\n'.join(lines)

def migrate_file(file_path: Path, dry_run: bool = True) -> Tuple[int, List[str]]:
    """Migrate print() to logging in a file"""
    if should_skip_file(file_path):
        return 0, []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return 0, [f"Error reading {file_path}: {e}"]
    
    original_content = content
    replacements = 0
    errors = []
    
    # Count print statements
    print_count = len(re.findall(r'\bprint\s*\(', content))
    
    if print_count == 0:
        return 0, []
    
    # Add logger import if needed
    if 'logger' not in content and print_count > 0:
        content = add_logger_import(content)
    
    # Replace print statements
    for pattern, replacement in PRINT_PATTERNS:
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
    logger.info("PRINT() TO LOGGING MIGRATION")
    logger.info("="*80)
    logger.info(f"Mode: {'DRY RUN' if dry_run else 'APPLYING CHANGES'}")
    print()
    
    root = Path('improved_pipeline')
    python_files = list(root.rglob('*.py'))
    
    total_replacements = 0
    files_modified = []
    
    for py_file in python_files:
        replacements, errors = migrate_file(py_file, dry_run=dry_run)
        
        if replacements > 0:
            total_replacements += replacements
            files_modified.append((py_file, replacements))
            status = 'Would modify' if dry_run else 'Modified'
            logger.info(f"{status}: {py_file} ({replacements} replacements)")
        
        if errors:
            for error in errors:
                logger.info(f"  ERROR: {error}")
    
    logger.info("\n" + "="*80)
    logger.info(f"Summary: {total_replacements} print() statements {'would be' if dry_run else 'were'} replaced")
    logger.info(f"Files {'to modify' if dry_run else 'modified'}: {len(files_modified)}")
    
    if dry_run:
        logger.info("\nRun with --apply to actually make changes")

if __name__ == '__main__':
    main()

