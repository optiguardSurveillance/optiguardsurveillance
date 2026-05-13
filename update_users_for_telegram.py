import sqlite3

conn = sqlite3.connect("deepalert.db")
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE users ADD COLUMN telegram_chat_id TEXT")
    print("✅ Added telegram_chat_id column")
except:
    print("⚠️ telegram_chat_id already exists")

try:
    cursor.execute("ALTER TABLE users ADD COLUMN telegram_verified INTEGER DEFAULT 0")
    print("✅ Added telegram_verified column")
except:
    print("⚠️ telegram_verified already exists")

try:
    cursor.execute("ALTER TABLE users ADD COLUMN activation_token TEXT")
    print("✅ Added activation_token column")
except:
    print("⚠️ activation_token already exists")

conn.commit()
conn.close()

print("🚀 Database upgrade complete")