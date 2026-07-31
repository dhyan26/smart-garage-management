from models.inventory import Inventory
from models.service import Service

def get_system_notifications():
    notifications = []
    
    # Low stock alerts
    low_stock = Inventory.query.filter(Inventory.quantity <= Inventory.min_stock_level).all()
    for item in low_stock:
        notifications.append({
            'type': 'warning',
            'title': 'Low Stock Warning',
            'message': f"Part '{item.part_name}' ({item.part_number}) is down to {item.quantity} units (Min: {item.min_stock_level}).",
            'link': '/inventory/low-stock'
        })
        
    # Ready for pickup alerts
    ready_services = Service.query.filter_by(status='Ready').all()
    for s in ready_services:
        notifications.append({
            'type': 'info',
            'title': 'Vehicle Ready for Pickup',
            'message': f"Job #{s.id} ({s.vehicle.license_plate}) marked Ready.",
            'link': f"/services/status/{s.id}"
        })
        
    return notifications
