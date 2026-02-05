from fastapi import FastAPI
from pydantic import BaseModel
import smtplib
import imaplib
import email
from email.mime.text import MIMEText
from datetime import datetime

app = FastAPI()

EMAIL = "ranimshaaban@aimicromind.com"
PASSWORD = "R235680##"


class EmailRequest(BaseModel):
    to: list[str]
    subject: str
    body: str


@app.post("/send_email")
def send_email_api(req: EmailRequest):
    msg = MIMEText(req.body)
    msg["From"] = EMAIL
    msg["To"] = ", ".join(req.to)
    msg["Subject"] = req.subject

    server = smtplib.SMTP("smtpout.secureserver.net", 587)
    server.starttls()
    server.login(EMAIL, PASSWORD)
    server.sendmail(EMAIL, req.to, msg.as_string())
    server.quit()

    return {"status": "Email sent"}


@app.get("/list_emails")
def list_emails_api():
    mail = imaplib.IMAP4_SSL("imap.secureserver.net", 993)
    mail.login(EMAIL, PASSWORD)
    mail.select("inbox")

    result, data = mail.search(None, "ALL")
    ids = data[0].split()

    emails = []
    for i in ids[-10:]:
        result, msg_data = mail.fetch(i, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])
        emails.append({
            "subject": msg["Subject"],
            "from": msg["From"],
            "date": msg["Date"]
        })

    mail.logout()
    return emails


@app.get("/emails_today")
def emails_today_api():
    mail = imaplib.IMAP4_SSL("imap.secureserver.net", 993)
    mail.login(EMAIL, PASSWORD)
    mail.select("inbox")

    today = datetime.now().strftime("%d-%b-%Y")
    result, data = mail.search(None, f'(ON "{today}")')
    ids = data[0].split()

    subjects = []
    for i in ids:
        result, msg_data = mail.fetch(i, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])
        subjects.append(msg["Subject"])

    mail.logout()
    return subjects
