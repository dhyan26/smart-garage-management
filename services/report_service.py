from sqlalchemy import func
from models import db
from models.service import Service
from models.invoice import Invoice
from models.inventory import Inventory
from models.customer import Customer
from models.vehicle import Vehicle
from models.mechanic import Mechanic

def get_dashboard_summary():
    total_customers = Customer.query.count()
    total_vehicles = Vehicle.query.count()
    active_services = Service.query.filter(Service.status.in_(['Pending', 'In Progress'])).count()
    completed_services = Service.query.filter_by(status='Completed').count()
    
    # Total Revenue from Paid/Partial invoices
    paid_revenue = db.session.query(func.sum(Invoice.final_amount)).filter(Invoice.payment_status == 'Paid').scalar() or 0.0
    pending_revenue = db.session.query(func.sum(Invoice.final_amount)).filter(Invoice.payment_status == 'Unpaid').scalar() or 0.0
    
    low_stock_count = Inventory.query.filter(Inventory.quantity <= Inventory.min_stock_level).count()

    return {
        'total_customers': total_customers,
        'total_vehicles': total_vehicles,
        'active_services': active_services,
        'completed_services': completed_services,
        'paid_revenue': float(paid_revenue),
        'pending_revenue': float(pending_revenue),
        'low_stock_count': low_stock_count
    }

def get_revenue_report_data():
    invoices = Invoice.query.order_by(Invoice.invoice_date.desc()).all()
    status_summary = {
        'Paid': float(db.session.query(func.sum(Invoice.final_amount)).filter_by(payment_status='Paid').scalar() or 0.0),
        'Unpaid': float(db.session.query(func.sum(Invoice.final_amount)).filter_by(payment_status='Unpaid').scalar() or 0.0),
        'Partial': float(db.session.query(func.sum(Invoice.final_amount)).filter_by(payment_status='Partial').scalar() or 0.0),
    }
    return invoices, status_summary

def get_service_report_data():
    services = Service.query.order_by(Service.created_at.desc()).all()
    status_counts = {
        'Pending': Service.query.filter_by(status='Pending').count(),
        'In Progress': Service.query.filter_by(status='In Progress').count(),
        'Ready': Service.query.filter_by(status='Ready').count(),
        'Completed': Service.query.filter_by(status='Completed').count(),
        'Cancelled': Service.query.filter_by(status='Cancelled').count(),
    }
    return services, status_counts

def get_inventory_report_data():
    inventory_items = Inventory.query.all()
    total_parts = len(inventory_items)
    low_stock = [item for item in inventory_items if item.is_low_stock]
    total_value = sum(float(item.unit_price) * item.quantity for item in inventory_items)
    return inventory_items, low_stock, total_value
