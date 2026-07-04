import sqlite3

def get_connection():

    conn = sqlite3.connect("insurance.db")

    conn.row_factory = sqlite3.Row

    return conn


def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    # ==========================
    # USERS TABLE
    # ==========================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        fullname TEXT NOT NULL,

        email TEXT UNIQUE NOT NULL,

        password TEXT NOT NULL,

        role TEXT DEFAULT 'user',

        signup_date TEXT

    )
    """)

    # ==========================
    # DEFAULT ADMIN
    # ==========================

    cursor.execute("""
    INSERT OR IGNORE INTO users
    (
        fullname,
        email,
        password,
        role,
        signup_date
    )
    VALUES
    (
        'Admin',
        'admin@gmail.com',
        'admin123',
        'admin',
        datetime('now')
    )
    """)

    # ==========================
    # PREDICTION HISTORY
    # ==========================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS prediction_history (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        fullname TEXT,

        email TEXT,

        age INTEGER,

        gender TEXT,

        bmi REAL,

        children INTEGER,

        smoker TEXT,

        region TEXT,

        predicted_cost REAL,

        date TEXT

    )
    """)

    conn.commit()
    conn.close()