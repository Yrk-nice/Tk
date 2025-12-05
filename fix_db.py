import sqlite3
import os

db_path = os.path.join('instance', 'app.db')
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print("Tables:", [t[0] for t in tables])
    
    # Check if rule exists, if not, create it manually to be sure
    if 'rule' not in [t[0] for t in tables]:
        print("Creating rule table...")
        cursor.execute("""
            CREATE TABLE rule (
                id INTEGER PRIMARY KEY,
                site_name VARCHAR(128) NOT NULL,
                domain VARCHAR(128),
                title_xpath VARCHAR(256),
                content_xpath VARCHAR(256),
                headers TEXT,
                created_at DATETIME
            );
        """)
        conn.commit()
        print("Rule table created.")
    else:
        print("Rule table already exists.")
        
    conn.close()
else:
    print("Database file not found.")
