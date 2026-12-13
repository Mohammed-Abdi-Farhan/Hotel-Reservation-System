import os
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

def inspect_database():
    print("="*70)
    print("🔍 DATABASE INSPECTOR - hotel_enterprise")
    print("="*70)

    # 1. List all tables
    print("\n📌 1. TABLES IN DATABASE")
    tables_query = "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name;"
    cols, rows = run_query(tables_query)
    print(tabulate(rows, headers=cols, tablefmt="grid"))

    # 2. List all columns
    print("\n📌 2. ALL COLUMNS (SCHEMA)")
    columns_query = """
        SELECT table_name, column_name, data_type 
        FROM information_schema.columns 
        WHERE table_schema = 'public' 
        ORDER BY table_name, ordinal_position;
    """
    cols, rows = run_query(columns_query)
    print(tabulate(rows, headers=cols, tablefmt="grid"))

    # 3. List all Foreign Keys
    print("\n📌 3. FOREIGN KEY RELATIONSHIPS")
    fk_query = """
        SELECT
            tc.table_name AS source_table, 
            kcu.column_name AS source_column, 
            ccu.table_name AS target_table,
            ccu.column_name AS target_column
        FROM information_schema.table_constraints AS tc 
        JOIN information_schema.key_column_usage AS kcu
          ON tc.constraint_name = kcu.constraint_name
          AND tc.table_schema = kcu.table_schema
        JOIN information_schema.constraint_column_usage AS ccu
          ON ccu.constraint_name = tc.constraint_name
          AND ccu.table_schema = tc.table_schema
        WHERE tc.constraint_type = 'FOREIGN KEY' 
        ORDER BY tc.table_name;
    """
    cols, rows = run_query(fk_query)
    if rows:
        print(tabulate(rows, headers=cols, tablefmt="grid"))
    else:
        print("No foreign keys found.")

    # 4. Row counts
    print("\n📌 4. ROW COUNTS (Data Volume)")
    row_count_query = """
        SELECT relname AS table_name, n_live_tup AS estimated_rows
        FROM pg_stat_user_tables 
        ORDER BY n_live_tup DESC;
    """
    cols, rows = run_query(row_count_query)
    print(tabulate(rows, headers=cols, tablefmt="grid"))
    
    print("\n" + "="*70)

if __name__ == "__main__":
    inspect_database()