import sqlite3

conn = sqlite3.connect("deepalert.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS detections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    time TEXT,
    source TEXT,
    image TEXT
)
""")

conn.commit()
conn.close()
