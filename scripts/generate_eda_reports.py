import os
import glob
import pandas as pd
from ydata_profiling import ProfileReport

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANDIDATE_DIR = os.path.join(ROOT_DIR, "data", "raw", "candidate_sources")
ECOCROP_DIR = os.path.join(ROOT_DIR, "data", "raw", "ecocrop")
REPORTS_DIR = os.path.join(ROOT_DIR, "docs", "eda_reports")

os.makedirs(REPORTS_DIR, exist_ok=True)

def generate_reports():
    print("Starting ydata-profiling Automated Report Generation...")
    
    files = glob.glob(os.path.join(CANDIDATE_DIR, "*.csv")) + glob.glob(os.path.join(ECOCROP_DIR, "*.csv"))

    for f in sorted(files):
        fname = os.path.basename(f)
        out_name = f"ydata_{os.path.splitext(fname)[0]}.html"
        out_path = os.path.join(REPORTS_DIR, out_name)
        print(f"Processing: {fname} ...")
        
        try:
            # Read CSV safely with encoding fallback
            df = None
            for enc in ['utf-8', 'latin1', 'cp1252']:
                try:
                    df = pd.read_csv(f, encoding=enc)
                    break
                except:
                    continue
            if df is None:
                print(f"Skipping {fname}: Failed to read encoding.")
                continue

            profile = ProfileReport(df, title=f"ydata-profiling: {fname}", minimal=True)
            profile.to_file(out_path)
            print(f"  [SAVED YDATA] {out_name}")
                
        except Exception as e:
            print(f"Error profiling {fname}: {e}")

if __name__ == "__main__":
    generate_reports()
