import sqlite3
import os

DB = os.path.join(os.path.dirname(__file__), "deepalert.db")

conn = sqlite3.connect(DB)
cur = conn.cursor()

cur.execute("""
    SELECT id, image_path
    FROM detections
    ORDER BY id DESC
    LIMIT 5
""")

rows = cur.fetchall()

for r in rows:
    print(r)

conn.close()
