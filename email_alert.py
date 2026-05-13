import smtplib
from email.message import EmailMessage

EMAIL_FROM = "goggabyter@gmail.com"
EMAIL_TO = "goggabyter@gmail.com"
EMAIL_PASSWORD = "cwjicorcqntqyyxw"

def send_email(image_path):
    msg = EmailMessage()
    msg["Subject"] = "🚨 DeepAlert: Human Detected"
    msg["From"] = EMAIL_FROM
    msg["To"] = EMAIL_TO
    msg.set_content("A person was detected by your camera.")

    with open(image_path, "rb") as f:
        msg.add_attachment(
            f.read(),
            maintype="image",
            subtype="jpeg",
            filename="alert.jpg"
        )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(EMAIL_FROM, EMAIL_PASSWORD)
        smtp.send_message(msg)
