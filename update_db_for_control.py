import sqlite3

DB = "deepalert.db"

conn = sqlite3.connect(DB)
cur = conn.cursor()

try:
    cur.execute("ALTER TABLE users ADD COLUMN system_armed INTEGER DEFAULT 1")
    print("✅ Added users.system_armed")
except:
    print("⚠️ users.system_armed already exists")

cur.execute("""
CREATE TABLE IF NOT EXISTS cameras (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    bypass_until TEXT DEFAULT NULL
)
""")
print("✅ Ensured cameras table exists")

cur.execute("SELECT COUNT(*) FROM cameras")
count = cur.fetchone()[0]

if count == 0:
    cur.execute("INSERT INTO cameras (name) VALUES (?)", ("Cam 1",))
    print("✅ Inserted Cam 1")
else:
    print("ℹ️ Cameras already exist")

conn.commit()
conn.close()

print("🚀 Database control setup complete")