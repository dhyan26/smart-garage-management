from datetime import datetime
from models import db

class Customer(db.Model):
    __tablename__ = 'customers'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    address = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    vehicles = db.relationship('Vehicle', backref='customer', lazy=True, cascade="all, delete-orphan")
    invoices = db.relationship('Invoice', backref='customer', lazy=True, cascade="all, delete-orphan")
    feedbacks = db.relationship('Feedback', backref='customer', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Customer {self.name} - {self.phone}>"
