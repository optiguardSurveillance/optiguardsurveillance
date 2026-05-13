import sqlite3
from datetime import datetime

DB = "deepalert.db"

import sqlite3
from datetime import datetime

DB = "deepalert.db"

def log_detection(source, media_path):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO detections (timestamp, source, image_path, dismissed)
        VALUES (?, ?, ?, 0)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        source,
        media_path
    ))

    conn.commit()
    conn.close()

    print("📝 Video detection logged correctly")

    print("📝 Logged detection to database")
