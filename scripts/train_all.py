import os
import sys
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

def main():
    print("="*60)
    print("Starting Training of All Model Stages...")
    print("="*60)
    
    experiments = [
        "experiments/02_random_forest_crop_classifier/train.py",
        "experiments/03_xgboost_crop_classifier/train.py",
        "experiments/04_lightgbm_crop_classifier/train.py",
        "experiments/05_catboost_crop_classifier/train.py",
        "experiments/06_yield_prediction_regression/train.py"
    ]
    
    for exp in experiments:
        exp_path = ROOT_DIR / exp
        if not exp_path.exists():
            print(f"Error: {exp} does not exist!")
            continue
            
        print(f"\n[RUNNING] Running training script: {exp}")
        result = subprocess.run([sys.executable, str(exp_path)], cwd=ROOT_DIR)
        
        if result.returncode == 0:
            print(f"[SUCCESS] Finished training script: {exp}")
        else:
            print(f"[ERROR] Error running training script: {exp} (exit code: {result.returncode})")
            sys.exit(result.returncode)
            
    print("\n" + "="*60)
    print("All models trained successfully!")
    print("="*60)

if __name__ == "__main__":
    main()
