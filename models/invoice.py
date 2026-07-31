from datetime import datetime
from models import db

class Invoice(db.Model):
    __tablename__ = 'invoices'

    id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(db.Integer, db.ForeignKey('services.id', ondelete='CASCADE'), unique=True, nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id', ondelete='CASCADE'), nullable=False)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    tax_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    discount_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    final_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    payment_status = db.Column(db.String(20), default='Unpaid')  # Unpaid, Paid, Partial
    payment_method = db.Column(db.String(50), default='Cash')  # Cash, Card, Bank Transfer, UPI
    pdf_path = db.Column(db.String(255), nullable=True)
    invoice_date = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Invoice #{self.id} - Service #{self.service_id} - ${self.final_amount} ({self.payment_status})>"
