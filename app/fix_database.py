import sys
import os
from tabulate import tabulate

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db_config import get_db_connection

def run_sql_script():
    conn = get_db_connection()
    if not conn:
        print("❌ Failed to connect to database.")
        return

    cur = conn.cursor()
    
    sql_commands = [
        # --- STEP 1: CLEAN NULLs ---
        "UPDATE Payment SET payment_date = CURRENT_TIMESTAMP WHERE payment_date IS NULL;",
        "ALTER TABLE Payment ALTER COLUMN payment_date SET DEFAULT CURRENT_TIMESTAMP, ALTER COLUMN payment_date SET NOT NULL;",
        
        "UPDATE Reservation SET total_amount = 0.00 WHERE total_amount IS NULL;",
        "ALTER TABLE Reservation ALTER COLUMN total_amount SET NOT NULL, ALTER COLUMN total_amount SET DEFAULT 0.00;",
        
        "UPDATE Reservation SET status = 'Pending' WHERE status IS NULL;",
        "ALTER TABLE Reservation ALTER COLUMN status SET NOT NULL, ALTER COLUMN status SET DEFAULT 'Pending';",
        
        "UPDATE Guest SET is_banned = FALSE WHERE is_banned IS NULL;",
        "ALTER TABLE Guest ALTER COLUMN is_banned SET DEFAULT FALSE, ALTER COLUMN is_banned SET NOT NULL;",
        
        # --- STEP 2: FIX DATA IMBALANCES ---
        """
        UPDATE Reservation r
        SET status = 'Pending'
        WHERE r.status IN ('Paid', 'Confirmed')
          AND NOT EXISTS (SELECT 1 FROM Payment p WHERE p.reservation_id = r.reservation_id);
        """,
        """
        UPDATE Reservation r
        SET status = 'Pending'
        WHERE r.status = 'Paid'
          AND NOT EXISTS (SELECT 1 FROM Payment p WHERE p.reservation_id = r.reservation_id AND p.amount > 0);
        """,
        
        # --- STEP 3: SANITIZE EXISTING STATUSES (THIS FIXES THE ERROR) ---
        # Force all variations of statuses into our strict list
        "UPDATE Reservation SET status = 'Pending' WHERE LOWER(status) LIKE '%pending%' OR LOWER(status) LIKE '%awaiting%';",
        "UPDATE Reservation SET status = 'Paid' WHERE LOWER(status) LIKE '%paid%';",
        "UPDATE Reservation SET status = 'Confirmed' WHERE LOWER(status) LIKE '%confirm%';",
        "UPDATE Reservation SET status = 'Cancelled' WHERE LOWER(status) LIKE '%cancel%' OR LOWER(status) LIKE '%reject%';",
        
        # Catch-all: If there are any other random statuses, force them to 'Pending'
        """UPDATE Reservation SET status = 'Pending' 
           WHERE status NOT IN ('Pending', 'Paid', 'Confirmed', 'Cancelled', 'Checked-In', 'Checked-Out', 'No-Show');""",
           
        # Sanitize Room Statuses just in case
        "UPDATE Room SET status = 'Available' WHERE LOWER(status) LIKE '%avail%';",
        "UPDATE Room SET status = 'Occupied' WHERE LOWER(status) LIKE '%occup%';",
        """UPDATE Room SET status = 'Cleaning' 
           WHERE status NOT IN ('Available', 'Occupied', 'Cleaning', 'Maintenance', 'Reserved');""",

        # --- STEP 4: ENFORCE STRICT CONSTRAINTS ---
        "ALTER TABLE Reservation DROP CONSTRAINT IF EXISTS check_reservation_status;",
        """ALTER TABLE Reservation ADD CONSTRAINT check_reservation_status 
           CHECK (status IN ('Pending', 'Paid', 'Confirmed', 'Cancelled', 'Checked-In', 'Checked-Out', 'No-Show'));""",
           
        "ALTER TABLE Payment DROP CONSTRAINT IF EXISTS check_payment_status;",
        """ALTER TABLE Payment ADD CONSTRAINT check_payment_status 
           CHECK (payment_status IN ('Pending', 'Completed', 'Failed', 'Refunded'));""",
           
        "ALTER TABLE Room DROP CONSTRAINT IF EXISTS check_room_status;",
        """ALTER TABLE Room ADD CONSTRAINT check_room_status 
           CHECK (status IN ('Available', 'Occupied', 'Cleaning', 'Maintenance', 'Reserved'));""",
           
        # --- STEP 5: ADD INDEXES FOR PERFORMANCE ---
        "CREATE INDEX IF NOT EXISTS idx_reservation_guest ON Reservation(guest_id);",
        "CREATE INDEX IF NOT EXISTS idx_reservation_status ON Reservation(status);",
        "CREATE INDEX IF NOT EXISTS idx_reservation_dates ON Reservation(check_in, check_out);",
        "CREATE INDEX IF NOT EXISTS idx_payment_res_id ON Payment(reservation_id);"
    ]

    print("🚀 Starting Database Solidification Process...\n")
    
    try:
        for i, query in enumerate(sql_commands, 1):
            cur.execute(query)
            if i % 3 == 0:
                print(f"✅ Progress: {i} queries executed successfully.")
        
        conn.commit()
        print("\n🎉 Database successfully cleaned, balanced, and secured!\n")
        
    except Exception as e:
        conn.rollback()
        print(f"\n❌ ERROR OCCURRED: {e}")
        print("🔄 Database changes rolled back to protect your data.\n")
        return
    finally:
        cur.close()
        conn.close()

    # --- FINAL VERIFICATION REPORT ---
    print("="*60)
    print("📊 FINAL DATABASE HEALTH REPORT")
    print("="*60)
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        report_queries = {
            "Total Properties": "SELECT COUNT(*) FROM Property;",
            "Total Rooms": "SELECT COUNT(*) FROM Room;",
            "Total Reservations": "SELECT COUNT(*) FROM Reservation;",
            "Successful Payments": "SELECT COUNT(*) FROM Payment WHERE payment_status = 'Completed';",
            "Banned Guests": "SELECT COUNT(*) FROM Guest WHERE is_banned = TRUE;",
            "Warehouse Records (Fact)": "SELECT COUNT(*) FROM fact_booking;"
        }
        
        results = []
        for title, query in report_queries.items():
            cur.execute(query)
            count = cur.fetchone()[0]
            results.append([title, count])
            
        print(tabulate(results, headers=["Metric", "Count"], tablefmt="grid"))
        print("\n✅ System is ready for Milestone 6 Presentation!")
        
    except Exception as e:
        print(f"Error generating report: {e}")
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    run_sql_script()