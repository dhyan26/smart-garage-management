from models import db
from models.invoice import Invoice
from models.service import Service
from utils.pdf_generator import generate_invoice_pdf
from utils.email_sender import send_invoice_email

def get_all_invoices():
    return Invoice.query.order_by(Invoice.invoice_date.desc()).all()

def get_invoice_by_id(invoice_id):
    return Invoice.query.get(invoice_id)

def get_invoice_by_service(service_id):
    return Invoice.query.filter_by(service_id=service_id).first()

def generate_invoice_for_service(service_id, tax_rate=8.0, discount_amount=0.0, payment_method='Cash'):
    service = Service.query.get(service_id)
    if not service:
        return None, "Service record not found."
    
    existing = Invoice.query.filter_by(service_id=service_id).first()
    if existing:
        return existing, "Invoice already generated."

    subtotal = float(service.calculate_total_actual_cost())
    if subtotal <= 0:
        subtotal = float(service.estimated_cost or 0.0)

    tax_val = (subtotal * float(tax_rate)) / 100.0
    discount_val = float(discount_amount or 0.0)
    final_val = max(0.0, subtotal + tax_val - discount_val)

    customer = service.vehicle.customer

    invoice = Invoice(
        service_id=service_id,
        customer_id=customer.id,
        total_amount=subtotal,
        tax_amount=tax_val,
        discount_amount=discount_val,
        final_amount=final_val,
        payment_status='Unpaid',
        payment_method=payment_method
    )
    db.session.add(invoice)
    db.session.commit()

    # Generate PDF
    pdf_rel_path = generate_invoice_pdf(invoice, service, customer, service.vehicle, service.service_parts)
    invoice.pdf_path = pdf_rel_path
    db.session.commit()

    # Optionally send Email
    if customer.email:
        send_invoice_email(customer.email, customer.name, invoice.id, pdf_rel_path)

    return invoice, None

def update_payment_status(invoice_id, payment_status, payment_method=None):
    invoice = Invoice.query.get(invoice_id)
    if not invoice:
        return None
    invoice.payment_status = payment_status
    if payment_method:
        invoice.payment_method = payment_method
    db.session.commit()
    return invoice
