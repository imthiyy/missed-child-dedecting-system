import sqlite3

# Connect to database
conn = sqlite3.connect('database/system.db')
cursor = conn.cursor()

# Create users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
)
""")

# Insert default admin
cursor.execute("""
INSERT OR IGNORE INTO users (name, email, password, role)
VALUES ('Admin', 'admin@gov.in', 'admin123', 'admin')
""")

conn.commit()
conn.close()

print("Database created and admin user added successfully.")
