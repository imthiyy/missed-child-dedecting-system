import sqlite3
import os

# Ensure database folder exists
os.makedirs("database", exist_ok=True)

# Connect to the SAME database used by app.py
conn = sqlite3.connect("database/system.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS alerts (
    alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
    child_id INTEGER,
    camera_name TEXT,
    location TEXT,
    snapshot_path TEXT,
    time TEXT,
    status TEXT
)
""")

conn.commit()
conn.close()

print("✅ Alerts table created successfully.")
