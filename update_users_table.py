import sqlite3

conn = sqlite3.connect("deepalert.db")
cur = conn.cursor()

try:
    cur.execute("ALTER TABLE users ADD COLUMN email TEXT")
except:
    pass

try:
    cur.execute("ALTER TABLE users ADD COLUMN phone TEXT")
except:
    pass

conn.commit()
conn.close()

print("✅ Database updated")
