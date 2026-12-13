from tabulate import tabulate
from db_config import get_db_connection

def run_query(query):
    """Executes a query using the connection from db_config.py"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query)
            columns = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
        return columns, rows
    finally:
        conn.close()

def revenue_per_branch():
    """Calculates total revenue per branch with formatting"""
    query = """
        SELECT 
            p.name AS branch, 
            TO_CHAR(SUM(f.revenue), 'FM999,999,999,999.00') AS total_revenue
        FROM fact_booking f
        JOIN property p ON p.property_id = f.property_id
        GROUP BY p.name
        ORDER BY SUM(f.revenue) DESC;
    """
    cols, rows = run_query(query)
    print("\n=== Total Revenue per Branch ===")
    print(tabulate(rows, headers=cols, tablefmt="grid"))

def top_room_types():
    """Calculates top 5 room types by revenue with formatting"""
    query = """
        SELECT 
            rt.name AS room_type, 
            TO_CHAR(SUM(f.revenue), 'FM999,999,999,999.00') AS total_revenue
        FROM fact_booking f
        JOIN room r ON r.room_id = f.room_id
        JOIN roomtype rt ON rt.type_id = r.type_id
        GROUP BY rt.name
        ORDER BY SUM(f.revenue) DESC
        LIMIT 5;
    """
    cols, rows = run_query(query)
    print("\n=== Top 5 Room Types by Revenue ===")
    print(tabulate(rows, headers=cols, tablefmt="grid"))

if __name__ == "__main__":
    print("📊 HOTEL ANALYTICS DASHBOARD 📊")
    revenue_per_branch()
    top_room_types()