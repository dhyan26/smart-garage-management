"""
Shared pytest configuration and fixtures for Smart Garage test suite.
"""
import pytest
from app import create_app
from models import db as _db


@pytest.fixture(scope='session')
def app():
    """Session-scoped test app with in-memory SQLite."""
    test_app = create_app('default')
    test_app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'WTF_CSRF_ENABLED': False,
        'SECRET_KEY': 'test-secret-key',
        'LOGIN_DISABLED': False,
    })
    with test_app.app_context():
        _db.create_all()
        yield test_app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture(scope='session')
def client(app):
    """Test client for HTTP requests."""
    return app.test_client()


@pytest.fixture(scope='session')
def db(app):
    """Database reference for direct model manipulation."""
    return _db


@pytest.fixture(scope='session')
def admin_user(app, db):
    """Seed and return an admin user."""
    from models.user import User
    with app.app_context():
        u = User.query.filter_by(username='testadmin').first()
        if not u:
            u = User(username='testadmin', email='testadmin@sg.com', role='admin')
            u.set_password('testpass123')
            db.session.add(u)
            db.session.commit()
        return u.id


@pytest.fixture
def logged_in_client(client, admin_user):
    """Client already authenticated as admin."""
    client.post('/login', data={'username': 'testadmin', 'password': 'testpass123'})
    yield client
    client.get('/logout')
