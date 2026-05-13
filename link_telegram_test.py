import sqlite3

conn = sqlite3.connect("deepalert.db")
cursor = conn.cursor()

cursor.execute("""
UPDATE users
SET telegram_chat_id = ?, telegram_verified = 1
WHERE id = 1
""", ("7635245028",))

conn.commit()
conn.close()

print("✅ Telegram linked to user")