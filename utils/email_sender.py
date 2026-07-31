import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from pathlib import Path
from flask import current_app

def send_invoice_email(to_email, customer_name, invoice_id, pdf_relative_path=None):
    """
    Sends or logs an invoice email notification.
    """
    subject = f"Invoice #INV-{invoice_id:05d} from Smart Garage"
    body = f"""Dear {customer_name},

Thank you for servicing your vehicle with Smart Garage.
Your invoice #INV-{invoice_id:05d} is ready. 

Please find attached your invoice copy or log into your portal for payment details.

Best regards,
Smart Garage Team
"""
    
    server = current_app.config.get('MAIL_SERVER')
    port = current_app.config.get('MAIL_PORT')
    username = current_app.config.get('MAIL_USERNAME')
    password = current_app.config.get('MAIL_PASSWORD')

    # If default mock email settings, log gracefully
    if not username or username == 'noreply@smartgarage.com':
        print(f"[MOCK EMAIL] Sent to {to_email} | Subject: {subject}")
        return True

    try:
        msg = MIMEMultipart()
        msg['From'] = username
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        if pdf_relative_path:
            full_path = Path(current_app.config['BASE_DIR']) / 'static' / pdf_relative_path
            if full_path.exists():
                with open(full_path, 'rb') as f:
                    part = MIMEApplication(f.read(), Name=full_path.name)
                    part['Content-Disposition'] = f'attachment; filename="{full_path.name}"'
                    msg.attach(part)

        with smtplib.SMTP(server, port) as smtp:
            smtp.starttls()
            smtp.login(username, password)
            smtp.send_message(msg)

        return True
    except Exception as e:
        print(f"[EMAIL ERROR] Failed to send email to {to_email}: {e}")
        return False
