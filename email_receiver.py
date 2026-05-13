import os
import email
import imaplib
from datetime import datetime

EMAIL = "goggabyter@gmail.com"
PASSWORD = "wcrtsfewkleyglxa"

SAVE_FOLDER = os.path.join("static", "inbox_images")

# Make sure folder exists
os.makedirs(SAVE_FOLDER, exist_ok=True)

def fetch_latest_image():
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(EMAIL, PASSWORD)
    mail.select("inbox")

    status, messages = mail.search(None, 'UNSEEN')
    if status != "OK":
        mail.logout()
        return None

    for num in messages[0].split():
        _, data = mail.fetch(num, "(RFC822)")
        msg = email.message_from_bytes(data[0][1])

        for part in msg.walk():
            if part.get_content_type().startswith("image"):
                filename = datetime.now().strftime("%Y%m%d_%H%M%S") + ".jpg"
                path = os.path.join(SAVE_FOLDER, filename)

                with open(path, "wb") as f:
                    f.write(part.get_payload(decode=True))

                mail.store(num, '+FLAGS', '\\Seen')
                mail.logout()
                return path

    mail.logout()
    return None


