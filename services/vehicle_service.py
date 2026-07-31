from models import db
from models.vehicle import Vehicle

def get_all_vehicles():
    return Vehicle.query.order_by(Vehicle.created_at.desc()).all()

def get_vehicle_by_id(vehicle_id):
    return Vehicle.query.get(vehicle_id)

def get_vehicles_by_customer(customer_id):
    return Vehicle.query.filter_by(customer_id=customer_id).all()

def create_vehicle(customer_id, make, model, year, license_plate, vin=None, mileage=0):
    existing_plate = Vehicle.query.filter_by(license_plate=license_plate).first()
    if existing_plate:
        return None, "License plate already registered."
    
    vehicle = Vehicle(
        customer_id=customer_id,
        make=make,
        model=model,
        year=int(year),
        license_plate=license_plate,
        vin=vin,
        mileage=int(mileage or 0)
    )
    db.session.add(vehicle)
    db.session.commit()
    return vehicle, None

def update_vehicle(vehicle_id, make, model, year, license_plate, vin=None, mileage=0):
    vehicle = Vehicle.query.get(vehicle_id)
    if not vehicle:
        return None, "Vehicle not found."
    
    vehicle.make = make
    vehicle.model = model
    vehicle.year = int(year)
    vehicle.license_plate = license_plate
    vehicle.vin = vin
    vehicle.mileage = int(mileage or 0)
    db.session.commit()
    return vehicle, None

def delete_vehicle(vehicle_id):
    vehicle = Vehicle.query.get(vehicle_id)
    if vehicle:
        db.session.delete(vehicle)
        db.session.commit()
        return True
    return False
