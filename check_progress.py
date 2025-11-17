"""
Quick script to check pipeline progress
"""

import os
import time
from datetime import datetime

print("="*60)
print("PIPELINE PROGRESS CHECK")
print("="*60)
print(f"Time: {datetime.now()}\n")

# Check if results directory exists
if os.path.exists('results'):
    files = os.listdir('results')
    print(f"Results directory exists with {len(files)} files:")
    for f in files:
        size = os.path.getsize(f'results/{f}')
        mtime = datetime.fromtimestamp(os.path.getmtime(f'results/{f}'))
        print(f"  - {f} ({size:,} bytes, modified: {mtime})")
else:
    print("Results directory not created yet - pipeline still running...")

# Check for any log files or output
print("\n" + "="*60)
print("Pipeline Status:")
print("="*60)

if os.path.exists('results'):
    if any('best_model' in f for f in os.listdir('results')):
        print("✓ Models have been trained!")
    if 'results_summary.json' in os.listdir('results'):
        print("✓ Results summary available!")
        print("\nPipeline appears to be complete or nearly complete.")
    else:
        print("⏳ Pipeline is still running (models training)...")
else:
    print("⏳ Pipeline is still running (preprocessing/training)...")

print("\nNote: Full pipeline with 4 models can take 30-60 minutes")
print("      depending on your system. Check back in a few minutes!")






