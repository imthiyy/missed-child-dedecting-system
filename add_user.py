import sqlite3

conn = sqlite3.connect('database/system.db')
cursor = conn.cursor()

cursor.execute("""
INSERT OR IGNORE INTO users (name, email, password, role)
VALUES ('Police Officer', 'user@gov.in', 'user123', 'user')
""")

conn.commit()
conn.close()

print("Police user added successfully.")
