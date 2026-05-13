import cv2
import time
from ultralytics import YOLO
from email_alert import send_email   # ← NEW LINE (email)

print("DeepAlert starting...")

# Load AI model
model = YOLO("yolov8n.pt")

# Open camera (0 = default webcam)
cap = cv2.VideoCapture(0)

last_detect = 0

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Camera not detected")
        break

    results = model(frame)

    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            if model.names[cls] == "person":
                now = time.time()
                if now - last_detect > 10:
                    print("🚨 HUMAN DETECTED!")
                    cv2.imwrite("alert.jpg", frame)

                    # SEND EMAIL ALERT  ← NEW LINE
                    send_email("alert.jpg")

                    last_detect = now

    time.sleep(0.2)

