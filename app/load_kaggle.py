import pandas as pd
from psycopg2.extras import execute_values
from db_config import get_db_connection

def load_kaggle_data():
    print("⏳ Reading Kaggle dataset...")
    
    df = pd.read_csv('../dataset/hotel_bookings.csv')
    
    df = df.fillna({'adr': 0, 'stays_in_weekend_nights': 0, 'stays_in_week_nights': 0, 'arrival_date_year': 2026, 'arrival_date_month': 1, 'arrival_date_day_of_month': 1})
    
    month_map = {'January': 1, 'February': 2, 'March': 3, 'April': 4, 'May': 5, 'June': 6, 
                 'July': 7, 'August': 8, 'September': 9, 'October': 10, 'November': 11, 'December': 12}
    
    print("🧹 Cleaning and transforming data...")
    fact_data = []
    
    for index, row in df.iterrows():
        res_id = index + 10000 
        room_id = 1 
        prop_id = 1 
        
        month = month_map.get(row['arrival_date_month'], 1)
        day = int(row['arrival_date_day_of_month'])
        year = int(row['arrival_date_year'])
        date_key = (year * 10000) + (month * 100) + day
        
        total_nights = row['stays_in_weekend_nights'] + row['stays_in_week_nights']
        revenue = float(row['adr']) * total_nights
        
        if revenue > 0:
            fact_data.append((res_id, room_id, prop_id, date_key, revenue))

    print(f"🚀 Bulk inserting {len(fact_data)} rows into Fact_Booking...")
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        print("🧹 Clearing old data and dropping constraints...")
        # 1. Clear old dummy data
        cur.execute("TRUNCATE TABLE Fact_Booking CASCADE;")
        
        # 2. Temporarily drop Foreign Keys
        cur.execute("ALTER TABLE Fact_Booking DROP CONSTRAINT IF EXISTS fact_booking_reservation_id_fkey;")
        cur.execute("ALTER TABLE Fact_Booking DROP CONSTRAINT IF EXISTS fact_booking_room_id_fkey;")
        cur.execute("ALTER TABLE Fact_Booking DROP CONSTRAINT IF EXISTS fact_booking_property_id_fkey;")
        cur.execute("ALTER TABLE Fact_Booking DROP CONSTRAINT IF EXISTS fact_booking_date_key_fkey;")
        
        # 3. Execute the bulk insert
        query = """
            INSERT INTO Fact_Booking (reservation_id, room_id, property_id, date_key, revenue) 
            VALUES %s
        """
        execute_values(cur, query, fact_data)
        conn.commit()
        print(f"✅ SUCCESS! {len(fact_data)} rows loaded.")
    except Exception as e:
        conn.rollback()
        print(f"❌ Error: {e}")
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    load_kaggle_data()