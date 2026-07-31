"""
Tests for mechanic creation, roster updates, availability, and deletion.
"""
import pytest
from app import create_app
from models import db as _db
from models.mechanic import Mechanic
from services.mechanic_service import (
    get_all_mechanics, get_available_mechanics, get_mechanic_by_id,
    create_mechanic, update_mechanic, delete_mechanic
)


@pytest.fixture(scope='module')
def app():
    test_app = create_app('testing')
    with test_app.app_context():
        _db.create_all()
        yield test_app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture(scope='module')
def db(app):
    return _db


class TestMechanicService:
    def test_create_mechanic(self, app, db):
        with app.app_context():
            m = create_mechanic(name='Bob Smith', phone='+1-555-4444', specialization='Transmission', status='Available', hourly_rate=55.0)
            assert m.id is not None
            assert m.name == 'Bob Smith'
            assert m.hourly_rate == 55.0

    def test_get_all_mechanics(self, app, db):
        with app.app_context():
            mechs = get_all_mechanics()
            assert len(mechs) >= 1

    def test_get_available_mechanics(self, app, db):
        with app.app_context():
            available = get_available_mechanics()
            assert any(m.name == 'Bob Smith' for m in available)

    def test_update_mechanic(self, app, db):
        with app.app_context():
            m = Mechanic.query.filter_by(name='Bob Smith').first()
            updated = update_mechanic(m.id, name='Bob Smith Jr.', phone='+1-555-4445', specialization='Transmission & Clutch', status='Busy', hourly_rate=65.0)
            assert updated.name == 'Bob Smith Jr.'
            assert updated.status == 'Busy'
            assert updated.hourly_rate == 65.0

    def test_delete_mechanic(self, app, db):
        with app.app_context():
            m = create_mechanic(name='Temp Tech', phone='+1-555-0000')
            mid = m.id
            success = delete_mechanic(mid)
            assert success is True
            assert get_mechanic_by_id(mid) is None
