from models import db
from models.inventory import Inventory

def get_all_inventory():
    return Inventory.query.order_by(Inventory.part_name.asc()).all()

def get_low_stock_items():
    return Inventory.query.filter(Inventory.quantity <= Inventory.min_stock_level).all()

def get_inventory_item_by_id(part_id):
    return Inventory.query.get(part_id)

def create_inventory_item(part_name, part_number, category, quantity, min_stock_level, unit_price, supplier=None):
    existing = Inventory.query.filter_by(part_number=part_number).first()
    if existing:
        return None, "Part number already exists."
    
    item = Inventory(
        part_name=part_name,
        part_number=part_number,
        category=category or 'General',
        quantity=int(quantity),
        min_stock_level=int(min_stock_level),
        unit_price=float(unit_price),
        supplier=supplier
    )
    db.session.add(item)
    db.session.commit()
    return item, None

def update_inventory_stock(part_id, added_quantity):
    item = Inventory.query.get(part_id)
    if not item:
        return None
    item.quantity += int(added_quantity)
    db.session.commit()
    return item

def update_inventory_item(part_id, part_name, part_number, category, quantity, min_stock_level, unit_price, supplier=None):
    item = Inventory.query.get(part_id)
    if not item:
        return None, "Part not found."
    
    item.part_name = part_name
    item.part_number = part_number
    item.category = category
    item.quantity = int(quantity)
    item.min_stock_level = int(min_stock_level)
    item.unit_price = float(unit_price)
    item.supplier = supplier
    db.session.commit()
    return item, None

def delete_inventory_item(part_id):
    item = Inventory.query.get(part_id)
    if item:
        db.session.delete(item)
        db.session.commit()
        return True
    return False
