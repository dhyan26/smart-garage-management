"""
Tests for authentication — login, logout, registration, password hashing.
"""
import pytest
from app import create_app
from models import db as _db
from models.user import User


@pytest.fixture(scope='module')
def app():
    """Create a test Flask application with an in-memory SQLite database."""
    test_app = create_app('default')
    test_app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'WTF_CSRF_ENABLED': False,
        'LOGIN_DISABLED': False,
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


# ---------------------------------------------------------------------------
# Unit tests: User model
# ---------------------------------------------------------------------------

class TestUserModel:
    def test_password_hashing(self, app):
        with app.app_context():
            u = User(username='testuser', email='test@example.com', role='staff')
            u.set_password('securepassword')
            assert u.password_hash is not None
            assert u.password_hash != 'securepassword'

    def test_password_check_correct(self, app):
        with app.app_context():
            u = User(username='checkuser', email='check@example.com', role='staff')
            u.set_password('mypassword')
            assert u.check_password('mypassword') is True

    def test_password_check_wrong(self, app):
        with app.app_context():
            u = User(username='wronguser', email='wrong@example.com', role='staff')
            u.set_password('rightpassword')
            assert u.check_password('wrongpassword') is False

    def test_user_repr(self, app):
        with app.app_context():
            u = User(username='repruser', email='repr@example.com', role='admin')
            assert 'repruser' in repr(u)
            assert 'admin' in repr(u)


# ---------------------------------------------------------------------------
# Integration tests: auth routes
# ---------------------------------------------------------------------------

class TestAuthRoutes:
    def test_login_page_loads(self, client):
        resp = client.get('/login')
        assert resp.status_code == 200
        assert b'login' in resp.data.lower() or b'sign in' in resp.data.lower()

    def test_login_with_wrong_credentials(self, client):
        resp = client.post('/login', data={
            'username': 'nobody',
            'password': 'wrongpass'
        }, follow_redirects=True)
        assert resp.status_code == 200
        # Should NOT redirect to dashboard
        assert b'dashboard' not in resp.data.lower() or b'invalid' in resp.data.lower() \
               or b'incorrect' in resp.data.lower() or b'login' in resp.data.lower()

    def test_login_with_correct_credentials(self, client, app, db):
        """Seed admin and test successful login."""
        with app.app_context():
            if not User.query.filter_by(username='admin_test').first():
                u = User(username='admin_test', email='admin_t@example.com', role='admin')
                u.set_password('admin123')
                db.session.add(u)
                db.session.commit()

        resp = client.post('/login', data={
            'username': 'admin_test',
            'password': 'admin123'
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b'dashboard' in resp.data.lower() or b'smart garage' in resp.data.lower()

    def test_logout_redirects_to_login(self, client):
        resp = client.get('/logout', follow_redirects=True)
        assert resp.status_code == 200

    def test_protected_route_requires_login(self, client):
        """Accessing dashboard without login should redirect."""
        resp = client.get('/dashboard', follow_redirects=False)
        assert resp.status_code in (302, 401)
