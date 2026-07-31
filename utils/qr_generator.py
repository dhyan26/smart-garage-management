import os
import qrcode
from pathlib import Path

def generate_service_qr(service_id, host_url="http://127.0.0.1:5000"):
    """
    Generates a QR code image for a service job card ticket.
    Saves image to static/uploads/qrs/qr_service_<id>.png
    """
    upload_dir = Path(__file__).resolve().parent.parent / 'static' / 'uploads' / 'qrs'
    os.makedirs(upload_dir, exist_ok=True)

    ticket_url = f"{host_url}/services/status/{service_id}"
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data(ticket_url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="#1e293b", back_color="#ffffff")
    filename = f"qr_service_{service_id}.png"
    filepath = upload_dir / filename
    img.save(filepath)

    return f"uploads/qrs/{filename}"
