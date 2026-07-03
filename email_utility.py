import smtplib
from datetime import datetime as dt
from email.mime.text import MIMEText

def send_validation_summary(gmail_user, gmail_password, recipients, cc_recipients, incoming_files, processed_files, unprocessed_files):
    if incoming_files > 0:
        body = (
            f"Total {incoming_files} incoming files processed\n"
            f"{processed_files} files passed validation\n"
            f"{unprocessed_files} files failed validation."
        )
    else:
        body = f"No incoming files found for {dt.now().strftime('%Y%m%d')}."

    msg = MIMEText(body)
    msg["Subject"] = f"Validation email {dt.now().strftime('%Y%m%d')}"
    msg["From"] = gmail_user
    msg["To"] = ", ".join(recipients)
    msg["Cc"] = ", ".join(cc_recipients)
    
    all_recipients = recipients + cc_recipients

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(gmail_user, gmail_password)
        server.sendmail(msg["From"], all_recipients, msg.as_string())
    print("Email sent successfully")
