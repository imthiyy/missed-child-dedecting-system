import sqlite3

conn = sqlite3.connect("database/system.db")
cursor = conn.cursor()

# Add last_seen column
try:
    cursor.execute("ALTER TABLE missing_children ADD COLUMN last_seen TEXT")
    print("last_seen column added")
except:
    print("last_seen already exists")

# Add registered_time column
try:
    cursor.execute("ALTER TABLE missing_children ADD COLUMN registered_time TEXT")
    print("registered_time column added")
except:
    print("registered_time already exists")

conn.commit()
conn.close()

print("Database fixed successfully")