import sqlite3

conn = sqlite3.connect('database/system.db')
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS missing_children (
    child_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    gender TEXT,
    last_seen_location TEXT,
    photo_path TEXT,
    status TEXT
)
""")

conn.commit()
conn.close()

print("Missing children table created successfully.")
