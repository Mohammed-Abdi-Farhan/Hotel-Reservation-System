import pandas as pd
import random
from datetime import datetime, timedelta

def extract_data():
    print("  [Extract] Pulling raw data from source...")
    
    # Simulating reading from a CSV file
    raw_data = []
    for i in range(50):
        raw_data.append({
            "property_id": random.choice([1, 2, 3, 4]),
            "room_id": random.randint(1, 28),
            "date_string": (datetime.now() - timedelta(days=random.randint(1, 365))).strftime("%Y-%m-%d"),
            "revenue_string": f"${random.uniform(100, 5000):.2f}",
            "reservation_id": random.randint(5000, 6000)
        })
        
    df = pd.DataFrame(raw_data)
    print(f"  [Extract] Successfully extracted {len(df)} raw records.")
    return df