import cv2
import sqlite3
from ultralytics import YOLO
from datetime import datetime
from telegram_alert import send_telegram_photo

# Load model once
model = YOLO("yolov8n.pt")

def analyze_image(image_path):
    image = cv2.imread(image_path)

    if image is None:
        print(f"❌ Could not load image {image_path}")
        return False

    results = model(image)
    person_found = False

    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])

            if model.names[cls] == "person":
                person_found = True

                # Get bounding box coordinates
                x1, y1, x2, y2 = map(int, box.xyxy[0])

                # Draw RED rectangle
                cv2.rectangle(
                    image,
                    (x1, y1),
                    (x2, y2),
                    (0, 0, 255),  # RED (BGR)
                    3
                )

                # Optional label
                cv2.putText(
                    image,
                    "PERSON",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 0, 255),
                    2
                )

    if person_found:
        # Overwrite image with boxed version
        cv2.imwrite(image_path, image)

        # Log detection to database
        log_detection(image_path)

        print("🚨 HUMAN DETECTED – BOX DRAWN")

        # ✅ SEND TO TELEGRAM
        try:
            send_telegram_photo(
                image_path,
                "🚨 Human detected by OptiGuard"
            )
            print("📲 Sent to Telegram successfully")
        except Exception as e:
            print(f"❌ Telegram send failed: {e}")

        return True

    return False


def log_detection(image_path):
    conn = sqlite3.connect("deepalert.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO detections (timestamp, source, image_path, dismissed)
        VALUES (?, ?, ?, 0)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Hikvision Image",
        image_path
    ))

    conn.commit()
    conn.close()

    print("📝 Detection logged correctly")
