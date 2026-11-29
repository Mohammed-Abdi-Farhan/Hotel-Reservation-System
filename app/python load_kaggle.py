import pandas as pd
from psycopg2.extras import execute_values
from db_config import get_db_connection

def load_kaggle_data():
    print("⏳ Reading Kaggle dataset...")
    
    # ⚠️ NOTICE: We changed the path to '../dataset/hotel_bookings.csv'
    df = pd.read_csv('../dataset/hotel_bookings.csv')
    
    # Clean up NaNs in the revenue and date columns
    df = df.fillna({'adr': 0, 'stays_in_weekend_nights': 0, 'stays_in_week_nights': 0, 'arrival_date_year': 2026, 'arrival_date_month': 1, 'arrival_date_day_of_month': 1})
    
    # Map months to numbers
    month_map = {'January': 1, 'February': 2, 'March': 3, 'April': 4, 'May': 5, 'June': 6, 
                 'July': 7, 'August': 8, 'September': 9, 'October': 10, 'November': 11, 'December': 12}
    
    print("🧹 Cleaning and transforming data...")
    fact_data = []
    
    # Loop through the massive dataset
    for index, row in df.iterrows():
        # Generate IDs
        res_id = index + 10000 
        room_id = 1 
        prop_id = 1 
        
        # Calculate Date Key (YYYYMMDD)
        month = month_map.get(row['arrival_date_month'], 1)
        day = int(row['arrival_date_day_of_month'])
        year = int(row['arrival_date_year'])
        date_key = (year * 10000) + (month * 100) + day
        
        # Calculate Revenue (Price per night * total nights)
        total_nights = row['stays_in_weekend_nights'] + row['stays_in_week_nights']
        revenue = float(row['adr']) * total_nights
        
        # Only add if there is actual revenue
        if revenue > 0:
            fact_data.append((res_id, room_id, prop_id, date_key, revenue))

    print(f"🚀 Bulk inserting {len(fact_data)} rows into Fact_Booking...")
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # The magic bulk insert command
        query = """
            INSERT INTO Fact_Booking (reservation_id, room_id, property_id, date_key, revenue) 
            VALUES %s
        """
        execute_values(cur, query, fact_data)
        conn.commit()
        print("✅ SUCCESS! Massive dataset loaded.")
    except Exception as e:
        conn.rollback()
        print(f"❌ Error: {e}")
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    load_kaggle_data()