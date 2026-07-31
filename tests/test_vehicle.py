"""
Tests for vehicle model and routes — creation, customer association.
"""
import pytest
from app import create_app
from models import db as _db
from models.customer import Customer
from models.vehicle import Vehicle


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
        # Create a seed customer
        c = Customer(name='Vehicle Owner', phone='+1-555-1000', email='owner@example.com')
        _db.session.add(c)
        _db.session.commit()
        yield test_app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture(scope='module')
def client(app):
    return app.test_client()


@pytest.fixture(scope='module')
def db(app):
    return _db


@pytest.fixture(scope='module')
def seed_customer_id(app):
    with app.app_context():
        c = Customer.query.filter_by(email='owner@example.com').first()
        return c.id


# ---------------------------------------------------------------------------
# Unit tests: Vehicle model
# ---------------------------------------------------------------------------

class TestVehicleModel:
    def test_vehicle_creation(self, app, db, seed_customer_id):
        with app.app_context():
            v = Vehicle(
                customer_id=seed_customer_id,
                make='Honda', model='Civic', year=2020,
                license_plate='ABC-001', vin='1HGBH41JXMN109186', mileage=12000
            )
            db.session.add(v)
            db.session.commit()
            found = Vehicle.query.filter_by(license_plate='ABC-001').first()
            assert found is not None
            assert found.make == 'Honda'
            assert found.model == 'Civic'

    def test_vehicle_customer_relationship(self, app, db, seed_customer_id):
        with app.app_context():
            v = Vehicle.query.filter_by(license_plate='ABC-001').first()
            assert v.customer is not None
            assert v.customer.name == 'Vehicle Owner'

    def test_vehicle_year_stored_correctly(self, app, db, seed_customer_id):
        with app.app_context():
            v = Vehicle.query.filter_by(license_plate='ABC-001').first()
            assert v.year == 2020

    def test_vehicle_repr(self, app, db, seed_customer_id):
        with app.app_context():
            v = Vehicle.query.filter_by(license_plate='ABC-001').first()
            r = repr(v)
            assert 'Honda' in r or 'Civic' in r or 'Vehicle' in r

    def test_vehicle_unique_license_plate(self, app, db, seed_customer_id):
        with app.app_context():
            v2 = Vehicle(
                customer_id=seed_customer_id,
                make='Ford', model='Focus', year=2019,
                license_plate='ABC-001'  # Duplicate
            )
            db.session.add(v2)
            with pytest.raises(Exception):
                db.session.commit()
            db.session.rollback()

    def test_vehicle_deletion(self, app, db, seed_customer_id):
        with app.app_context():
            v = Vehicle(
                customer_id=seed_customer_id,
                make='BMW', model='3 Series', year=2022,
                license_plate='DEL-999'
            )
            db.session.add(v)
            db.session.commit()
            vid = v.id
            db.session.delete(v)
            db.session.commit()
            assert Vehicle.query.get(vid) is None

    def test_multiple_vehicles_per_customer(self, app, db, seed_customer_id):
        with app.app_context():
            v1 = Vehicle(customer_id=seed_customer_id, make='Audi', model='A4',
                         year=2021, license_plate='MULTI-01')
            v2 = Vehicle(customer_id=seed_customer_id, make='VW', model='Golf',
                         year=2019, license_plate='MULTI-02')
            db.session.add_all([v1, v2])
            db.session.commit()
            c = Customer.query.get(seed_customer_id)
            assert len(c.vehicles) >= 2
