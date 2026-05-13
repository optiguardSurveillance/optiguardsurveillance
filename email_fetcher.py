import email
import imaplib
import os
from datetime import datetime

EMAIL = "goggabyter@gmail.com"
PASSWORD = "wcrtsfewkleyglxa"

SAVE_FOLDER = "static/inbox_images"

def fetch_images_from_email():
    if not os.path.exists(SAVE_FOLDER):
        os.makedirs(SAVE_FOLDER)

    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(EMAIL, PASSWORD)
    mail.select("inbox")

    status, messages = mail.search(None, 'UNSEEN')
    if status != "OK":
        mail.logout()
        return []

    image_paths = []

    for num in messages[0].split():
        _, data = mail.fetch(num, "(RFC822)")
        msg = email.message_from_bytes(data[0][1])

        for part in msg.walk():
            if part.get_content_type().startswith("image"):
                filename = datetime.now().strftime("%Y%m%d_%H%M%S_%f") + ".jpg"
                path = os.path.join(SAVE_FOLDER, filename)

                with open(path, "wb") as f:
                    f.write(part.get_payload(decode=True))

                image_paths.append(path.replace("\\", "/"))

        mail.store(num, '+FLAGS', '\\Seen')

    mail.logout()
    return image_paths
