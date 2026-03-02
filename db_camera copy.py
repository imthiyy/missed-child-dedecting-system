import sqlite3

conn = sqlite3.connect('database/system.db')
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS cameras (
    camera_id INTEGER PRIMARY KEY AUTOINCREMENT,
    camera_name TEXT,
    location TEXT,
    video_path TEXT,
    status TEXT
)
""")

conn.commit()
conn.close()

print("Cameras table created successfully.")
