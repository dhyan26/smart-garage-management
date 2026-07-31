from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from services.service_service import (
    get_all_services, get_service_by_id, create_service, add_part_to_service,
    update_service_status, remove_part_from_service
)
from services.vehicle_service import get_all_vehicles
from services.mechanic_service import get_available_mechanics
from services.inventory_service import get_all_inventory

service_bp = Blueprint('services', __name__, url_prefix='/services')

@service_bp.route('/')
@login_required
def service_list():
    services = get_all_services()
    return render_template('services/service_list.html', services=services)

@service_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_service_route():
    vehicles = get_all_vehicles()
    mechanics = get_available_mechanics()
    
    if request.method == 'POST':
        vehicle_id = request.form.get('vehicle_id')
        mechanic_id = request.form.get('mechanic_id')
        service_type = request.form.get('service_type')
        description = request.form.get('description')
        estimated_cost = request.form.get('estimated_cost', 0.0)

        if not vehicle_id or not service_type:
            flash("Vehicle and Service Type are required.", "warning")
            return render_template('services/create_service.html', vehicles=vehicles, mechanics=mechanics)

        service = create_service(vehicle_id, mechanic_id, service_type, description, estimated_cost)
        flash(f"Job Card #{service.id} created successfully!", "success")
        return redirect(url_for('services.update_service', service_id=service.id))

    return render_template('services/create_service.html', vehicles=vehicles, mechanics=mechanics)

@service_bp.route('/update/<int:service_id>', methods=['GET', 'POST'])
@login_required
def update_service(service_id):
    service = get_service_by_id(service_id)
    if not service:
        flash("Service card not found.", "danger")
        return redirect(url_for('services.service_list'))

    inventory_items = get_all_inventory()

    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'update_status':
            status = request.form.get('status')
            labor_hours = request.form.get('labor_hours')
            s, err = update_service_status(service_id, status, labor_hours)
            if err:
                flash(err, "danger")
            else:
                flash(f"Job #{service_id} status updated to '{status}'.", "success")

        elif action == 'add_part':
            inventory_id = request.form.get('inventory_id')
            quantity = request.form.get('quantity', 1)
            ok, msg = add_part_to_service(service_id, inventory_id, quantity)
            if ok:
                flash(msg, "success")
            else:
                flash(msg, "danger")

        elif action == 'remove_part':
            service_part_id = request.form.get('service_part_id')
            ok, msg = remove_part_from_service(service_id, service_part_id)
            if ok:
                flash(msg, "info")
            else:
                flash(msg, "danger")

        return redirect(url_for('services.update_service', service_id=service_id))

    return render_template('services/update_service.html', service=service, inventory_items=inventory_items)

@service_bp.route('/status/<int:service_id>')
def service_status(service_id):
    service = get_service_by_id(service_id)
    if not service:
        flash("Service card not found.", "danger")
        return redirect(url_for('auth.login'))
    return render_template('services/service_status.html', service=service)
