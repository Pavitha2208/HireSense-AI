import sqlite3

def create_connection():
    conn = sqlite3.connect("hiresense.db", check_same_thread=False)
    return conn

conn = create_connection()
cursor = conn.cursor()

def create_tables():

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT,
        age INTEGER,
        email TEXT,
        phone TEXT,
        dob TEXT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT,
        extra_info TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS internships (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_name TEXT,
        title TEXT,
        description TEXT,
        eligibility TEXT,
        skills TEXT,
        duration TEXT,
        stipend TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_username TEXT,
        internship_id INTEGER,
        resume_text TEXT,
        score REAL,
        suitability TEXT,
        status TEXT
    )
    """)

    conn.commit()
