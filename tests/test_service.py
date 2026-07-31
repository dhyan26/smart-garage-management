"""
Tests for service job cards — creation, status updates, part addition, cost calculation.
"""
import pytest
from app import create_app
from models import db as _db
from models.customer import Customer
from models.vehicle import Vehicle
from models.mechanic import Mechanic
from models.inventory import Inventory
from models.service import Service, ServicePart


@pytest.fixture(scope='module')
def app():
    test_app = create_app('default')
    test_app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'WTF_CSRF_ENABLED': False,
    })
    with test_app.app_context():
        _db.create_all()
        # Seed data
        c = Customer(name='Test Customer', phone='+1-555-2000', email='svc@example.com')
        m = Mechanic(name='Test Mech', phone='+1-555-3000',
                     specialization='General', status='Available', hourly_rate=50.00)
        part = Inventory(part_name='Test Oil', part_number='T-OIL-01',
                         category='Fluids', quantity=20, min_stock_level=5, unit_price=30.00)
        _db.session.add_all([c, m, part])
        _db.session.commit()
        v = Vehicle(customer_id=c.id, make='Toyota', model='Corolla',
                    year=2022, license_plate='SVC-001')
        _db.session.add(v)
        _db.session.commit()
        yield test_app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture(scope='module')
def db(app):
    return _db


def _get_ids(app):
    with app.app_context():
        v = Vehicle.query.filter_by(license_plate='SVC-001').first()
        m = Mechanic.query.filter_by(name='Test Mech').first()
        p = Inventory.query.filter_by(part_number='T-OIL-01').first()
        return v.id, m.id, p.id


class TestServiceModel:
    def test_service_creation(self, app, db):
        vid, mid, _ = _get_ids(app)
        with app.app_context():
            s = Service(vehicle_id=vid, mechanic_id=mid,
                        service_type='Oil Change', status='Pending',
                        labor_hours=1.5, estimated_cost=75.00)
            db.session.add(s)
            db.session.commit()
            found = Service.query.filter_by(service_type='Oil Change').first()
            assert found is not None
            assert found.status == 'Pending'

    def test_service_status_update(self, app, db):
        with app.app_context():
            s = Service.query.filter_by(service_type='Oil Change').first()
            s.status = 'In Progress'
            db.session.commit()
            assert Service.query.get(s.id).status == 'In Progress'

    def test_add_part_to_service(self, app, db):
        vid, mid, pid = _get_ids(app)
        with app.app_context():
            s = Service.query.filter_by(service_type='Oil Change').first()
            part = Inventory.query.get(pid)
            sp = ServicePart(service_id=s.id, inventory_id=pid,
                             quantity=2, unit_price=part.unit_price)
            db.session.add(sp)
            db.session.commit()
            assert len(s.service_parts) == 1

    def test_parts_cost_calculation(self, app, db):
        with app.app_context():
            s = Service.query.filter_by(service_type='Oil Change').first()
            cost = s.calculate_total_parts_cost()
            assert cost == pytest.approx(60.00, abs=0.01)  # 2 × $30.00

    def test_labor_cost_calculation(self, app, db):
        with app.app_context():
            s = Service.query.filter_by(service_type='Oil Change').first()
            labor = s.calculate_total_labor_cost()
            assert labor == pytest.approx(75.00, abs=0.01)  # 1.5h × $50.00/hr

    def test_total_actual_cost(self, app, db):
        with app.app_context():
            s = Service.query.filter_by(service_type='Oil Change').first()
            total = s.calculate_total_actual_cost()
            assert total == pytest.approx(135.00, abs=0.01)  # parts + labor

    def test_service_completion(self, app, db):
        from datetime import datetime
        with app.app_context():
            s = Service.query.filter_by(service_type='Oil Change').first()
            s.status = 'Completed'
            s.completion_date = datetime.utcnow()
            db.session.commit()
            updated = Service.query.get(s.id)
            assert updated.status == 'Completed'
            assert updated.completion_date is not None

    def test_service_repr(self, app, db):
        with app.app_context():
            s = Service.query.filter_by(service_type='Oil Change').first()
            assert 'Oil Change' in repr(s) or 'Service' in repr(s)
