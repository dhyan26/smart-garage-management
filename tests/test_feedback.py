"""
Tests for customer feedback submission and retrieval.
"""
import pytest
from app import create_app
from models import db as _db
from models.customer import Customer
from models.vehicle import Vehicle
from models.service import Service
from models.feedback import Feedback


@pytest.fixture(scope='module')
def app():
    test_app = create_app('testing')
    with test_app.app_context():
        _db.create_all()
        c = Customer(name='Feedback Customer', phone='+1-555-6666')
        _db.session.add(c)
        _db.session.commit()
        v = Vehicle(customer_id=c.id, make='Honda', model='Accord', year=2020, license_plate='FB-202')
        _db.session.add(v)
        _db.session.commit()
        s = Service(vehicle_id=v.id, service_type='Tire Alignment', status='Completed')
        _db.session.add(s)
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


class TestFeedback:
    def test_submit_feedback(self, client, app, db):
        with app.app_context():
            s = Service.query.filter_by(service_type='Tire Alignment').first()
            sid = s.id

        resp = client.post(f'/feedback/submit/{sid}', data={
            'rating': '5',
            'comments': 'Excellent and quick service!'
        }, follow_redirects=True)
        assert resp.status_code == 200

        with app.app_context():
            fb = Feedback.query.filter_by(service_id=sid).first()
            assert fb is not None
            assert fb.rating == 5
            assert 'Excellent' in fb.comments

    def test_feedback_list_requires_login(self, client):
        resp = client.get('/feedback/', follow_redirects=False)
        assert resp.status_code in (302, 401)
