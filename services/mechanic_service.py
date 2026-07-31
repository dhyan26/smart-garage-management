from models import db
from models.mechanic import Mechanic

def get_all_mechanics():
    return Mechanic.query.order_by(Mechanic.name.asc()).all()

def get_available_mechanics():
    return Mechanic.query.filter_by(status='Available').all()

def get_mechanic_by_id(mechanic_id):
    return Mechanic.query.get(mechanic_id)

def create_mechanic(name, phone, specialization='General Maintenance', status='Available', hourly_rate=45.0):
    mechanic = Mechanic(
        name=name,
        phone=phone,
        specialization=specialization,
        status=status,
        hourly_rate=float(hourly_rate)
    )
    db.session.add(mechanic)
    db.session.commit()
    return mechanic

def update_mechanic(mechanic_id, name, phone, specialization, status, hourly_rate):
    mechanic = Mechanic.query.get(mechanic_id)
    if not mechanic:
        return None
    mechanic.name = name
    mechanic.phone = phone
    mechanic.specialization = specialization
    mechanic.status = status
    mechanic.hourly_rate = float(hourly_rate)
    db.session.commit()
    return mechanic

def delete_mechanic(mechanic_id):
    mechanic = Mechanic.query.get(mechanic_id)
    if mechanic:
        db.session.delete(mechanic)
        db.session.commit()
        return True
    return False
