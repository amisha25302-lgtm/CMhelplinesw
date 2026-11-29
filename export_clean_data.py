"""Utility to convert raw complaint Excel exports into an optimized, fast Parquet dataset.

This allows deploying the dashboard without ever committing or exposing the raw Excel/CSV spreadsheets.
"""

from pathlib import Path
import sys
from data_loader import load_complaint_data

def main():
    data_dir = Path(__file__).parent / "data"
    excel_candidates = list(data_dir.glob("*.xlsx"))
    
    if not excel_candidates:
        print("No Excel files found in data/ to convert.")
        sys.exit(0)
        
    latest_excel = sorted(excel_candidates, key=lambda p: p.stat().st_mtime, reverse=True)[0]
    print(f"Reading and processing: {latest_excel.name}...")
    
    df, report_date = load_complaint_data(latest_excel)
    parquet_out = data_dir / "cm_helpline_data.parquet"
    
    df.to_parquet(parquet_out, compression="snappy", index=False)
    print(f"Successfully exported {len(df):,} records to: {parquet_out}")
    print(f"Report reference date: {report_date.strftime('%Y-%m-%d')}")
    print("You can now safely deploy the dashboard using cm_helpline_data.parquet!")

if __name__ == "__main__":
    main()
