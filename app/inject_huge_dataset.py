import random
from datetime import date, timedelta
from psycopg2.extras import execute_values
from psycopg2 import errors
from db_config import get_db_connection

def inject_data():
    print("⏳ Connecting to database...")
    conn = get_db_connection()
    if not conn:
        print("❌ Connection failed.")
        return
    cur = conn.cursor()

    try:
        print("🧹 Clearing old live data (Reservations, Payments, Guests, Persons)...")
        cur.execute("TRUNCATE TABLE Payment, Reservation, Guest, Person RESTART IDENTITY CASCADE;")
        conn.commit()

        # 1. GENERATE 1,000 USERS
        print("👥 Generating 1,000 Users...")
        first_names = ["John", "Jane", "Alice", "Bob", "Charlie", "Diana", "Bruce", "Clark", "Tony", "Natasha", "Steve", "Peter", "Wanda", "Stephen", "Carol"]
        last_names = ["Doe", "Smith", "Johnson", "Williams", "Brown", "Prince", "Wayne", "Kent", "Stark", "Romanoff", "Rogers", "Parker", "Maximoff", "Strange", "Danvers"]
        vips = ["Standard", "Silver", "Gold", "Platinum", "Diamond", "Ambassador"]
        password = "password123" 

        users_data = []
        for i in range(1, 1001):
            fname = random.choice(first_names)
            lname = random.choice(last_names)
            email = f"user{i}@apex.com"
            phone = f"+25470000{i:04d}"
            users_data.append((fname, lname, email, phone, password))

        execute_values(cur, "INSERT INTO Person (first_name, last_name, email, phone, password) VALUES %s", users_data)
        
        guests_data = [(i, random.randint(0, 5000), random.choice(vips)) for i in range(1, 1001)]
        execute_values(cur, "INSERT INTO Guest (person_id, loyalty_points, vip_status) VALUES %s", guests_data)
        conn.commit()
        
        print("🏨 Generating 5,000 Reservations and Payments...")
        
        # Get all room IDs
        cur.execute("SELECT room_id FROM Room;")
        rooms = [row[0] for row in cur.fetchall()]

        success_count = 0
        fail_count = 0

        # 2. GENERATE 5,000 RESERVATIONS
        for _ in range(5000):
            guest_id = random.randint(1, 1000)
            room_id = random.choice(rooms)
            
            # Random past dates to avoid GiST constraint conflicts with the future (2026) dates
            start_date = date(2023, 1, 1) + timedelta(days=random.randint(0, 600))
            end_date = start_date + timedelta(days=random.randint(1, 10))
            status = random.choice(["Confirmed", "Completed", "Cancelled"])
            amount = random.randint(100, 3000)

            try:
                cur.execute("""
                    INSERT INTO Reservation (guest_id, room_id, check_in, check_out, status, total_amount) 
                    VALUES (%s, %s, %s, %s, %s, %s) RETURNING reservation_id
                """, (guest_id, room_id, start_date, end_date, status, amount))
                
                res_id = cur.fetchone()[0]

                if status in ('Confirmed', 'Completed'):
                    cur.execute("""
                        INSERT INTO Payment (reservation_id, amount, payment_method, payment_status)
                        VALUES (%s, %s, %s, %s)
                    """, (res_id, amount, "Credit Card", "Completed"))
                
                # Commit every successful booking so it saves to the DB
                conn.commit() 
                success_count += 1

            except errors.ExclusionViolation:
                # If the GiST constraint catches an overlap, rollback JUST this insert and continue
                conn.rollback()
                fail_count += 1
            except Exception as e:
                conn.rollback()
                print(f"Unexpected error: {e}")

        print(f"✅ SUCCESS! Injected {success_count} valid Reservations.")
        print(f"⚠️ {fail_count} Reservations were skipped due to the GiST double-booking constraint (expected behavior).")

    except Exception as e:
        conn.rollback()
        print(f"❌ Fatal Error: {e}")
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    inject_data()