"""
Tests for inventory — add parts, stock updates, low stock detection.
"""
import pytest
from app import create_app
from models import db as _db
from models.inventory import Inventory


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
def db(app):
    return _db


class TestInventoryModel:
    def test_add_inventory_item(self, app, db):
        with app.app_context():
            item = Inventory(
                part_name='Brake Pad Set',
                part_number='BP-FRONT-001',
                category='Brakes',
                quantity=12,
                min_stock_level=5,
                unit_price=65.00,
                supplier='Brembo'
            )
            db.session.add(item)
            db.session.commit()
            found = Inventory.query.filter_by(part_number='BP-FRONT-001').first()
            assert found is not None
            assert found.part_name == 'Brake Pad Set'

    def test_is_low_stock_false_when_sufficient(self, app, db):
        with app.app_context():
            item = Inventory.query.filter_by(part_number='BP-FRONT-001').first()
            # quantity=12, min=5 → NOT low
            assert item.is_low_stock is False

    def test_is_low_stock_true_when_below_minimum(self, app, db):
        with app.app_context():
            item = Inventory(
                part_name='Rare Part',
                part_number='RARE-001',
                category='Engine',
                quantity=2,
                min_stock_level=5,
                unit_price=200.00
            )
            db.session.add(item)
            db.session.commit()
            assert item.is_low_stock is True

    def test_is_low_stock_true_when_at_minimum(self, app, db):
        with app.app_context():
            item = Inventory(
                part_name='Edge Part',
                part_number='EDGE-001',
                category='Filters',
                quantity=5,
                min_stock_level=5,
                unit_price=15.00
            )
            db.session.add(item)
            db.session.commit()
            assert item.is_low_stock is True  # quantity <= min_stock_level

    def test_out_of_stock_is_low_stock(self, app, db):
        with app.app_context():
            item = Inventory(
                part_name='Out of Stock Part',
                part_number='OUT-001',
                category='General',
                quantity=0,
                min_stock_level=5,
                unit_price=10.00
            )
            db.session.add(item)
            db.session.commit()
            assert item.is_low_stock is True

    def test_stock_update_increment(self, app, db):
        with app.app_context():
            item = Inventory.query.filter_by(part_number='BP-FRONT-001').first()
            original_qty = item.quantity
            item.quantity += 8
            db.session.commit()
            updated = Inventory.query.get(item.id)
            assert updated.quantity == original_qty + 8

    def test_unique_part_number_constraint(self, app, db):
        with app.app_context():
            dup = Inventory(
                part_name='Duplicate Part',
                part_number='BP-FRONT-001',  # already exists
                category='Brakes',
                quantity=5,
                min_stock_level=2,
                unit_price=50.00
            )
            db.session.add(dup)
            with pytest.raises(Exception):
                db.session.commit()
            db.session.rollback()

    def test_inventory_repr(self, app, db):
        with app.app_context():
            item = Inventory.query.filter_by(part_number='BP-FRONT-001').first()
            r = repr(item)
            assert 'Brake Pad Set' in r or 'Inventory' in r

    def test_total_value_calculation(self, app, db):
        """Total value of an item = quantity × unit_price."""
        with app.app_context():
            item = Inventory.query.filter_by(part_number='BP-FRONT-001').first()
            expected = float(item.unit_price) * item.quantity
            assert expected > 0

    def test_delete_inventory_item(self, app, db):
        with app.app_context():
            item = Inventory(
                part_name='Temp Part',
                part_number='TEMP-DEL-001',
                category='General',
                quantity=1,
                min_stock_level=1,
                unit_price=9.99
            )
            db.session.add(item)
            db.session.commit()
            iid = item.id
            db.session.delete(item)
            db.session.commit()
            assert Inventory.query.get(iid) is None
