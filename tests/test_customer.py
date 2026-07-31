"""
Tests for customer CRUD operations.
"""
import pytest
from app import create_app
from models import db as _db
from models.customer import Customer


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
        yield test_app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture(scope='module')
def client(app):
    return app.test_client()


@pytest.fixture(scope='module')
def db(app):
    return _db


def _login(client, db, app):
    """Helper: create admin and log in."""
    from models.user import User
    with app.app_context():
        if not User.query.filter_by(username='admin').first():
            u = User(username='admin', email='admin@sg.com', role='admin')
            u.set_password('admin123')
            db.session.add(u)
            db.session.commit()
    client.post('/login', data={'username': 'admin', 'password': 'admin123'})


# ---------------------------------------------------------------------------
# Unit tests: Customer model
# ---------------------------------------------------------------------------

class TestCustomerModel:
    def test_customer_creation(self, app, db):
        with app.app_context():
            c = Customer(name='Jane Doe', phone='+1-555-1111', email='jane@example.com')
            db.session.add(c)
            db.session.commit()
            found = Customer.query.filter_by(email='jane@example.com').first()
            assert found is not None
            assert found.name == 'Jane Doe'

    def test_customer_repr(self, app, db):
        with app.app_context():
            c = Customer.query.filter_by(email='jane@example.com').first()
            assert c is not None
            assert 'Jane Doe' in repr(c) or 'Customer' in repr(c)

    def test_customer_defaults(self, app, db):
        with app.app_context():
            c = Customer(name='No Address', phone='+1-555-9999')
            db.session.add(c)
            db.session.commit()
            assert c.id is not None
            assert c.address is None
            assert c.created_at is not None

    def test_customer_update(self, app, db):
        with app.app_context():
            c = Customer.query.filter_by(email='jane@example.com').first()
            c.phone = '+1-555-9876'
            db.session.commit()
            updated = Customer.query.get(c.id)
            assert updated.phone == '+1-555-9876'

    def test_customer_delete(self, app, db):
        with app.app_context():
            c = Customer(name='Delete Me', phone='+1-000-0000', email='delete@example.com')
            db.session.add(c)
            db.session.commit()
            cid = c.id
            db.session.delete(c)
            db.session.commit()
            assert Customer.query.get(cid) is None


# ---------------------------------------------------------------------------
# Integration tests: customer routes
# ---------------------------------------------------------------------------

class TestCustomerRoutes:
    def setup_method(self, method):
        pass

    def test_customer_list_requires_login(self, client):
        resp = client.get('/customers/', follow_redirects=False)
        assert resp.status_code in (302, 401)

    def test_add_customer_post(self, client, app, db):
        _login(client, db, app)
        resp = client.post('/customers/add', data={
            'name': 'Route Customer',
            'phone': '+1-555-4321',
            'email': 'route@example.com',
            'address': '123 Test St'
        }, follow_redirects=True)
        assert resp.status_code == 200

        with app.app_context():
            c = Customer.query.filter_by(email='route@example.com').first()
            assert c is not None
            assert c.name == 'Route Customer'

    def test_customer_list_shows_customers(self, client, app, db):
        _login(client, db, app)
        resp = client.get('/customers/', follow_redirects=True)
        assert resp.status_code == 200
