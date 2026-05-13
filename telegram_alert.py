import requests

# 🔐 Replace with your real bot token
BOT_TOKEN = "8503132816:AAGlDYiwzdp4_0Vy1eQzW2-rt1-dPCF6dxo"

# 📲 Replace with your chat ID
CHAT_ID = "7635245028"


def send_telegram_photo(image_path, caption="🚨 Human detected by OptiGuard"):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"

    with open(image_path, "rb") as photo:
        files = {"photo": photo}
        data = {
            "chat_id": CHAT_ID,
            "caption": caption
        }

        response = requests.post(url, data=data, files=files)

    return response.json()


# 🔥 NEW CODE — SEND VIDEO TO TELEGRAM (ADDED, NOTHING REMOVED)
def send_telegram_video(video_path, caption="🎥 Human detection video"):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"

    with open(video_path, "rb") as video:
        files = {"video": video}
        data = {
            "chat_id": CHAT_ID,
            "caption": caption,
            "supports_streaming": True
        }

        response = requests.post(url, data=data, files=files)

    return response.json()
