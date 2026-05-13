print("DEBUG: file started")
print("🔥 IMAGE_ANALYZER WITH TELEGRAM LOADED")

import time
import sqlite3
from datetime import datetime

from email_fetcher import fetch_images_from_email
from image_analyzer import analyze_image
from video_creator import create_video_from_images
from db_logger import log_detection

# 🔥 NEW TELEGRAM IMPORT — ADDED
from telegram_alert import send_telegram_photo, send_telegram_video


def is_system_armed():
    conn = sqlite3.connect("deepalert.db")
    cur = conn.cursor()
    cur.execute("SELECT system_armed FROM users WHERE telegram_verified = 1 LIMIT 1")
    row = cur.fetchone()
    conn.close()

    if not row:
        return True

    return row[0] == 1


def is_cam_bypassed(cam_id=1):
    conn = sqlite3.connect("deepalert.db")
    cur = conn.cursor()
    cur.execute("SELECT bypass_until FROM cameras WHERE id = ?", (cam_id,))
    row = cur.fetchone()
    conn.close()

    if not row or not row[0]:
        return False

    try:
        until = datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S")
        return datetime.now() < until
    except:
        return False


print("📧 Waiting for Hikvision email images...")

# 🔥 NEW TELEGRAM CODE — Cooldown to prevent spam
last_alert_time = 0
ALERT_COOLDOWN = 60  # seconds

# ✅ NEW STATE TRACKER — so it only prints when status changes
last_state = None

while True:
    armed = is_system_armed()
    bypassed = is_cam_bypassed(1)

    current_state = (armed, bypassed)

    # ✅ Only print when state changes
    if current_state != last_state:
        if not armed:
            print("⛔ System DISARMED — skipping alerts")
        elif bypassed:
            print("🟡 Cam 1 BYPASSED — skipping alerts")
        else:
            print("✅ System ARMED and Cam 1 ACTIVE — monitoring normally")

        last_state = current_state

    # ✅ CHECK CONTROL STATE FIRST
    if not armed:
        time.sleep(10)
        continue

    if bypassed:
        time.sleep(10)
        continue

    image_paths = fetch_images_from_email()

    if image_paths:
        print(f"📸 {len(image_paths)} images received")

        person_found = False

        for img in image_paths:
            if analyze_image(img):
                person_found = True

        if person_found:
            video_path = create_video_from_images(image_paths)

            # ✅ STEP 3 — DEBUG LINE (MUST BE HERE)
            print("DEBUG VIDEO PATH:", video_path)

            if video_path:
                log_detection("Hikvision Video", video_path)
                print("🎥 VIDEO EVENT CREATED")

                # 🔥 NEW TELEGRAM CODE — PHOTO + VIDEO ALERT
                now = time.time()

                if now - last_alert_time > ALERT_COOLDOWN:
                    try:
                        # 📸 Send photo
                        send_telegram_photo(
                            image_paths[0],
                            "🚨 HUMAN DETECTED by OptiGuard\n📍 Camera: Hikvision\n⏰ Just now"
                        )

                        # 🎥 Send video
                        send_telegram_video(
                            video_path,
                            "🎥 Detection clip\n🚨 Human detected by OptiGuard"
                        )

                        print("📲 Telegram photo + video sent")
                        last_alert_time = now

                    except Exception as e:
                        print("❌ Telegram failed:", e)

            else:
                print("❌ Video creation failed")

        else:
            print("❌ No human detected in any image")

    time.sleep(10)