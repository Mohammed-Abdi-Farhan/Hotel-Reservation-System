import sys
import os

# Add the root directory (Hotel-Reservation-System) to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# FIX: Import from the 'app' folder
from app.db_config import get_db_connection
from psycopg2.extras import execute_values

def load_data(df):
    print("  [Load] Inserting clean data into PostgreSQL Data Warehouse...")
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Convert DataFrame to list of tuples for bulk insert
        records = df.to_records(index=False).tolist()
        
        # Use execute_values for lightning-fast bulk insertion
        insert_query = """
            INSERT INTO fact_booking (property_id, room_id, date_key, revenue, reservation_id)
            VALUES %s
        """
        
        execute_values(cur, insert_query, records)
        conn.commit()
        print(f"  [Load] Successfully loaded {len(records)} rows into fact_booking!")
        
    except Exception as e:
        conn.rollback()
        print(f"  [Load] FAILED: {e}")
    finally:
        cur.close()
        conn.close()