from datetime import datetime
from models import db
from models.service import Service, ServicePart
from models.inventory import Inventory
from models.mechanic import Mechanic
from utils.qr_generator import generate_service_qr

def get_all_services():
    return Service.query.order_by(Service.created_at.desc()).all()

def get_service_by_id(service_id):
    return Service.query.get(service_id)

def create_service(vehicle_id, mechanic_id, service_type, description=None, estimated_cost=0.0):
    service = Service(
        vehicle_id=vehicle_id,
        mechanic_id=mechanic_id if mechanic_id else None,
        service_type=service_type,
        description=description,
        status='Pending',
        estimated_cost=float(estimated_cost or 0.0)
    )
    db.session.add(service)
    db.session.commit()

    # Generate QR Code for Ticket Tracking
    qr_path = generate_service_qr(service.id)
    service.qr_code_path = qr_path

    # If mechanic assigned, update mechanic status to Busy
    if mechanic_id:
        mech = Mechanic.query.get(mechanic_id)
        if mech:
            mech.status = 'Busy'

    db.session.commit()
    return service

def add_part_to_service(service_id, inventory_id, quantity):
    service = Service.query.get(service_id)
    part = Inventory.query.get(inventory_id)
    
    if not service or not part:
        return False, "Service or Part not found."
    
    if part.quantity < int(quantity):
        return False, f"Insufficient stock for {part.part_name}. Only {part.quantity} left."

    # Check if part already added to service
    existing_sp = ServicePart.query.filter_by(service_id=service_id, inventory_id=inventory_id).first()
    if existing_sp:
        existing_sp.quantity += int(quantity)
    else:
        sp = ServicePart(
            service_id=service_id,
            inventory_id=inventory_id,
            quantity=int(quantity),
            unit_price=part.unit_price
        )
        db.session.add(sp)

    # Deduct stock quantity
    part.quantity -= int(quantity)
    
    # Recalculate actual cost
    db.session.commit()
    service.actual_cost = service.calculate_total_actual_cost()
    db.session.commit()
    return True, "Part added to service."

def update_service_status(service_id, status, labor_hours=None):
    service = Service.query.get(service_id)
    if not service:
        return None, "Service card not found."
    
    service.status = status
    if labor_hours is not None:
        service.labor_hours = float(labor_hours)
    
    if status == 'Completed':
        service.completion_date = datetime.utcnow()
        # Free mechanic if assigned
        if service.mechanic:
            service.mechanic.status = 'Available'
    elif status == 'In Progress' and service.mechanic:
        service.mechanic.status = 'Busy'

    service.actual_cost = service.calculate_total_actual_cost()
    db.session.commit()
    return service, None

def remove_part_from_service(service_id, service_part_id):
    sp = ServicePart.query.get(service_part_id)
    if not sp or sp.service_id != service_id:
        return False, "Service part item not found."

    service = Service.query.get(service_id)
    part = Inventory.query.get(sp.inventory_id)

    if part:
        part.quantity += sp.quantity

    db.session.delete(sp)
    db.session.commit()

    if service:
        service.actual_cost = service.calculate_total_actual_cost()
        db.session.commit()

    return True, "Part removed from service and inventory stock restored."

