import sys
import os

# Add the parent directory (app folder) to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db_config import get_db_connection
from psycopg2 import errors

def search_available_rooms(property_id, start_date, end_date):
    """Business logic to find available rooms."""
    conn = get_db_connection()
    if not conn: return []
    cur = conn.cursor()
    query = """
        SELECT r.room_number, rt.name, rt.base_price
        FROM Room r
        JOIN RoomType rt ON r.type_id = rt.type_id
        WHERE r.property_id = %s AND r.status != 'Maintenance'
        AND NOT EXISTS (
            SELECT 1 FROM Reservation res
            WHERE res.room_id = r.room_id AND res.status = 'Confirmed'
            AND daterange(res.check_in, res.check_out, '[]') && daterange(%s, %s, '[]')
        ) ORDER BY rt.base_price ASC;
    """
    try:
        cur.execute(query, (property_id, start_date, end_date))
        return cur.fetchall()
    except Exception as e: 
        print(f"Error: {e}")
        return []
    finally: 
        cur.close()
        conn.close()

def make_booking(email, prop_id, room_number, check_in, check_out, amount):
    """Business logic to create a booking."""
    conn = get_db_connection()
    if not conn: return False, "Database connection failed."
    cur = conn.cursor()
    try:
        cur.execute("CALL sp_make_reservation(%s, %s, %s, %s, %s, %s)", 
                    (email, prop_id, room_number, check_in, check_out, amount))
        conn.commit()
        return True, "✅ Booking Successful! Payment processed and Data Warehouse updated."
    except errors.ExclusionViolation:
        conn.rollback()
        return False, "❌ ERROR: Double Booking Prevented by GiST Constraint!"
    except errors.RaiseException as e:
        conn.rollback()
        return False, f"❌ ERROR: {e.diag.message_primary}"
    except Exception as e:
        conn.rollback()
        return False, f"❌ Error: {e}"
    finally: 
        cur.close()
        conn.close()

def get_revenue_analytics():
    """Business logic for OLAP analytics (Week 14)."""
    conn = get_db_connection()
    if not conn: return []
    cur = conn.cursor()
    query = """
        SELECT p.name AS Property, rt.name AS Room_Type, COUNT(f.fact_id) AS Bookings, SUM(f.revenue) AS Total_Revenue
        FROM Fact_Booking f
        JOIN Room r ON f.room_id = r.room_id
        JOIN RoomType rt ON r.type_id = rt.type_id
        JOIN Property p ON f.property_id = p.property_id
        GROUP BY p.name, rt.name
        ORDER BY Total_Revenue DESC;
    """
    try:
        cur.execute(query)
        return cur.fetchall()
    except Exception as e: 
        print(f"Error: {e}")
        return []
    finally: 
        cur.close()
        conn.close()

# =========================================================================
# NEW MILESTONE 6 ADDITIONS
# =========================================================================

def get_top_rooms():
    """Fetches the Top 5 Room Types by Revenue (Week 14 Analytics)"""
    conn = get_db_connection()
    if not conn: return []
    cur = conn.cursor()
    query = """
        SELECT rt.name AS room_type, SUM(f.revenue) AS total_revenue
        FROM Fact_Booking f
        JOIN Room r ON r.room_id = f.room_id
        JOIN RoomType rt ON rt.type_id = r.type_id
        GROUP BY rt.name
        ORDER BY SUM(f.revenue) DESC
        LIMIT 5;
    """
    try:
        cur.execute(query)
        rows = cur.fetchall()
        # Convert the rows into a JSON-friendly dictionary list
        return [{"room_type": row[0], "total_revenue": float(row[1])} for row in rows]
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        cur.close()
        conn.close()

def get_xml_analytics():
    """Fetches revenue per branch as XML (Week 8 Semi-Structured Data)"""
    conn = get_db_connection()
    if not conn: return "<error>Database connection failed</error>"
    cur = conn.cursor()
    # PostgreSQL's built-in function to convert a query directly to XML
    query = """
        SELECT query_to_xml(
            'SELECT p.name AS branch, SUM(f.revenue) AS total_revenue 
             FROM Fact_Booking f 
             JOIN Property p ON p.property_id = f.property_id 
             GROUP BY p.name', 
            true, false, ''
        );
    """
    try:
        cur.execute(query)
        xml_data = cur.fetchone()[0]
        return xml_data
    except Exception as e:
        print(f"Error: {e}")
        return f"<error>{str(e)}</error>"
    finally:
        cur.close()
        conn.close()