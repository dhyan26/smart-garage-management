"""
Tests for report and dashboard data aggregations.
"""
import pytest
from app import create_app
from models import db as _db
from models.customer import Customer
from models.vehicle import Vehicle
from models.service import Service
from models.inventory import Inventory
from models.invoice import Invoice
from services.report_service import (
    get_dashboard_summary, get_revenue_report_data,
    get_service_report_data, get_inventory_report_data
)


@pytest.fixture(scope='module')
def app():
    test_app = create_app('testing')
    with test_app.app_context():
        _db.create_all()
        # Seed test dataset
        c = Customer(name='Report Customer', phone='+1-555-5555')
        p = Inventory(part_name='Filter', part_number='FLT-001', category='Filters', quantity=2, min_stock_level=5, unit_price=15.0)
        _db.session.add_all([c, p])
        _db.session.commit()

        v = Vehicle(customer_id=c.id, make='Nissan', model='Altima', year=2021, license_plate='REP-101')
        _db.session.add(v)
        _db.session.commit()

        s1 = Service(vehicle_id=v.id, service_type='Oil Change', status='Completed')
        s2 = Service(vehicle_id=v.id, service_type='Diagnostic', status='Pending')
        _db.session.add_all([s1, s2])
        _db.session.commit()

        inv = Invoice(service_id=s1.id, customer_id=c.id, total_amount=50.0, tax_amount=4.0, discount_amount=0.0, final_amount=54.0, payment_status='Paid', payment_method='Cash')
        _db.session.add(inv)
        _db.session.commit()

        yield test_app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture(scope='module')
def db(app):
    return _db


class TestReportService:
    def test_dashboard_summary(self, app, db):
        with app.app_context():
            summary = get_dashboard_summary()
            assert summary['total_customers'] >= 1
            assert summary['total_vehicles'] >= 1
            assert summary['active_services'] >= 1
            assert summary['completed_services'] >= 1
            assert summary['paid_revenue'] == pytest.approx(54.0, abs=0.01)

    def test_revenue_report_data(self, app, db):
        with app.app_context():
            invoices, summary = get_revenue_report_data()
            assert len(invoices) >= 1
            assert summary['Paid'] == pytest.approx(54.0, abs=0.01)

    def test_service_report_data(self, app, db):
        with app.app_context():
            services, status_counts = get_service_report_data()
            assert len(services) >= 2
            assert status_counts['Pending'] >= 1
            assert status_counts['Completed'] >= 1

    def test_inventory_report_data(self, app, db):
        with app.app_context():
            items, low_stock, total_value = get_inventory_report_data()
            assert len(items) >= 1
            assert len(low_stock) >= 1
            assert total_value > 0
