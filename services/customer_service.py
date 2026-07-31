from models import db
from models.customer import Customer

def get_all_customers():
    return Customer.query.order_by(Customer.created_at.desc()).all()

def get_customer_by_id(customer_id):
    return Customer.query.get(customer_id)

def create_customer(name, phone, email=None, address=None):
    customer = Customer(name=name, phone=phone, email=email, address=address)
    db.session.add(customer)
    db.session.commit()
    return customer

def update_customer(customer_id, name, phone, email=None, address=None):
    customer = Customer.query.get(customer_id)
    if not customer:
        return None
    customer.name = name
    customer.phone = phone
    customer.email = email
    customer.address = address
    db.session.commit()
    return customer

def delete_customer(customer_id):
    customer = Customer.query.get(customer_id)
    if customer:
        db.session.delete(customer)
        db.session.commit()
        return True
    return False
