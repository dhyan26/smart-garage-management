"""
Tests for invoice generation, totals calculation, payment updates, and PDF creation.
"""
import pytest
from app import create_app
from models import db as _db
from models.customer import Customer
from models.vehicle import Vehicle
from models.mechanic import Mechanic
from models.inventory import Inventory
from models.service import Service, ServicePart
from models.invoice import Invoice
from services.invoice_service import generate_invoice_for_service, update_payment_status, get_all_invoices, get_invoice_by_id


@pytest.fixture(scope='module')
def app():
    test_app = create_app('testing')
    with test_app.app_context():
        _db.create_all()
        # Seed test customer, vehicle, mechanic, service
        c = Customer(name='Invoice Customer', phone='+1-555-8888', email='inv@example.com')
        m = Mechanic(name='Invoice Mech', phone='+1-555-7777', hourly_rate=60.0)
        part = Inventory(part_name='Brake Rotor', part_number='BR-001', category='Brakes', quantity=10, min_stock_level=2, unit_price=80.0)
        _db.session.add_all([c, m, part])
        _db.session.commit()

        v = Vehicle(customer_id=c.id, make='Ford', model='Mustang', year=2023, license_plate='INV-777')
        _db.session.add(v)
        _db.session.commit()

        s = Service(vehicle_id=v.id, mechanic_id=m.id, service_type='Brake Service', status='Completed', labor_hours=2.0, estimated_cost=200.0)
        _db.session.add(s)
        _db.session.commit()

        sp = ServicePart(service_id=s.id, inventory_id=part.id, quantity=2, unit_price=part.unit_price)
        _db.session.add(sp)
        _db.session.commit()

        yield test_app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture(scope='module')
def db(app):
    return _db


class TestInvoiceService:
    def test_generate_invoice_success(self, app, db):
        with app.app_context():
            s = Service.query.filter_by(service_type='Brake Service').first()
            inv, err = generate_invoice_for_service(s.id, tax_rate=10.0, discount_amount=20.0, payment_method='Credit Card')
            assert err is None
            assert inv is not None
            # Subtotal = 2.0h * $60 (labor=$120) + 2 * $80 (parts=$160) = $280.0
            assert float(inv.total_amount) == pytest.approx(280.0, abs=0.01)
            # Tax = 10% of 280 = $28.0
            assert float(inv.tax_amount) == pytest.approx(28.0, abs=0.01)
            # Final = 280 + 28 - 20 = $288.0
            assert float(inv.final_amount) == pytest.approx(288.0, abs=0.01)
            assert inv.payment_status == 'Unpaid'
            assert inv.pdf_path is not None

    def test_generate_invoice_duplicate(self, app, db):
        with app.app_context():
            s = Service.query.filter_by(service_type='Brake Service').first()
            inv, err = generate_invoice_for_service(s.id)
            assert inv is not None
            assert err == "Invoice already generated."

    def test_update_payment_status(self, app, db):
        with app.app_context():
            s = Service.query.filter_by(service_type='Brake Service').first()
            inv = Invoice.query.filter_by(service_id=s.id).first()
            updated = update_payment_status(inv.id, payment_status='Paid', payment_method='Debit Card')
            assert updated.payment_status == 'Paid'
            assert updated.payment_method == 'Debit Card'

    def test_get_all_invoices(self, app, db):
        with app.app_context():
            invoices = get_all_invoices()
            assert len(invoices) >= 1

    def test_get_invoice_by_id(self, app, db):
        with app.app_context():
            inv = Invoice.query.first()
            fetched = get_invoice_by_id(inv.id)
            assert fetched is not None
            assert fetched.id == inv.id
