import os
import sys
from pathlib import Path

# Add the project root to the sys.path so we can import from scripts
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

from scripts.audit_and_process import audit_and_process
from scripts.generate_eda_reports import generate_reports

def main():
    print("="*60)
    print("STAGE 1: EDA & DATA CONTRACT AUDIT")
    print("="*60)
    
    print("\n--- Running Data Audit and Processing ---")
    try:
        audit_and_process()
    except Exception as e:
        print(f"Audit failed: {e}")
        return

    print("\n--- Generating Automated EDA Reports ---")
    try:
        generate_reports()
    except Exception as e:
        print(f"EDA Report generation failed: {e}")
        
    print("\nSTAGE 1 COMPLETE. Ready for model training.")

if __name__ == "__main__":
    main()
