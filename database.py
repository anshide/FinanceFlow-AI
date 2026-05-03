import sqlite3

def create_connection():
    # Adding a timeout helps prevent "database is locked" errors on Windows
    # when multiple Streamlit threads or external programs access the DB.
    conn = sqlite3.connect("bills.db", timeout=15.0)
    return conn

def create_table():
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vendor TEXT,
        date TEXT,
        amount REAL,
        category TEXT,
        raw_text TEXT
    )
    """)

    conn.commit()
    conn.close()

def insert_bill(vendor, date, amount, category, raw_text):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO bills (vendor, date, amount, category, raw_text)
    VALUES (?, ?, ?, ?, ?)
    """, (vendor, date, amount, category, raw_text))

    conn.commit()
    conn.close()

def get_all_bills():
    conn = create_connection()
    # To return rows as dictionaries for easy pandas conversion
    conn.row_factory = sqlite3.Row 
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM bills ORDER BY id DESC")
    rows = cursor.fetchall()
    
    conn.close()
    
    # Convert sqlite3.Row objects to dictionaries
    return [dict(row) for row in rows]