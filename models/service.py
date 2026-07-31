from datetime import datetime
from models import db

class ServicePart(db.Model):
    __tablename__ = 'service_parts'

    id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(db.Integer, db.ForeignKey('services.id', ondelete='CASCADE'), nullable=False)
    inventory_id = db.Column(db.Integer, db.ForeignKey('inventory.id', ondelete='RESTRICT'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)

    part = db.relationship('Inventory', backref='used_in_services')

class Service(db.Model):
    __tablename__ = 'services'

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id', ondelete='CASCADE'), nullable=False)
    mechanic_id = db.Column(db.Integer, db.ForeignKey('mechanics.id', ondelete='SET NULL'), nullable=True)
    service_type = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(30), default='Pending')  # Pending, In Progress, Ready, Completed, Cancelled
    labor_hours = db.Column(db.Numeric(5, 2), default=0.00)
    estimated_cost = db.Column(db.Numeric(10, 2), default=0.00)
    actual_cost = db.Column(db.Numeric(10, 2), default=0.00)
    qr_code_path = db.Column(db.String(255), nullable=True)
    start_date = db.Column(db.DateTime, default=datetime.utcnow)
    completion_date = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    service_parts = db.relationship('ServicePart', backref='service', lazy=True, cascade="all, delete-orphan")
    invoice = db.relationship('Invoice', backref='service', uselist=False, cascade="all, delete-orphan")
    feedbacks = db.relationship('Feedback', backref='service', lazy=True, cascade="all, delete-orphan")

    def calculate_total_parts_cost(self):
        return sum(float(sp.unit_price) * sp.quantity for sp in self.service_parts)

    def calculate_total_labor_cost(self):
        rate = float(self.mechanic.hourly_rate) if self.mechanic and self.mechanic.hourly_rate else 45.0
        return float(self.labor_hours or 0.0) * rate

    def calculate_total_actual_cost(self):
        return self.calculate_total_parts_cost() + self.calculate_total_labor_cost()

    def __repr__(self):
        return f"<Service #{self.id} - {self.service_type} ({self.status})>"
