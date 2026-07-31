from datetime import datetime
from models import db

class Mechanic(db.Model):
    __tablename__ = 'mechanics'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    specialization = db.Column(db.String(100), default='General Maintenance')
    status = db.Column(db.String(20), default='Available')  # Available, Busy, On Leave
    hourly_rate = db.Column(db.Numeric(10, 2), default=45.00)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    services = db.relationship('Service', backref='mechanic', lazy=True)

    def __repr__(self):
        return f"<Mechanic {self.name} - {self.specialization}>"
