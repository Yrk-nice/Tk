import sqlite3
import os

db_path = os.path.join('instance', 'app.db')
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check if scraping_rule exists and drop it
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='scraping_rule';")
    if cursor.fetchone():
        print("Dropping old table 'scraping_rule'...")
        cursor.execute("DROP TABLE scraping_rule;")
    
    # Check rule table structure
    cursor.execute("PRAGMA table_info(rule);")
    columns = cursor.fetchall()
    print("Columns in 'rule' table:")
    for col in columns:
        print(col)
        
    conn.commit()
    conn.close()
    print("Done.")
