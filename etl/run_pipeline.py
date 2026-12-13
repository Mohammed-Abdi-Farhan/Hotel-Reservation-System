import sys
import os
import time

# Add the etl directory to the python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from extract import extract_data
from transform import transform_data
from load import load_data

def run_etl():
    print("="*50)
    print("🏭 ENTERPRISE HOTEL DATA ETL PIPELINE")
    print("="*50)
    
    start_time = time.time()

    try:
        # Step 1: Extract
        raw_df = extract_data()
        time.sleep(1) # Pause for realistic pipeline feel

        # Step 2: Transform
        clean_df = transform_data(raw_df)
        time.sleep(1)

        # Step 3: Load
        load_data(clean_df)

        print("\n" + "="*50)
        print(f"✅ ETL PIPELINE COMPLETED SUCCESSFULLY IN {round(time.time() - start_time, 2)}s")
        print("="*50)

    except Exception as e:
        print(f"\n❌ ETL PIPELINE CRASHED: {e}")

if __name__ == "__main__":
    run_etl()