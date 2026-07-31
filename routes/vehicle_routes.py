from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from services.vehicle_service import (
    get_all_vehicles, get_vehicle_by_id, create_vehicle, update_vehicle, delete_vehicle
)
from services.customer_service import get_all_customers
from utils.validators import validate_license_plate, validate_vin

vehicle_bp = Blueprint('vehicles', __name__, url_prefix='/vehicles')

@vehicle_bp.route('/')
@login_required
def vehicle_list():
    vehicles = get_all_vehicles()
    return render_template('vehicles/vehicle_list.html', vehicles=vehicles)

@vehicle_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_vehicle():
    customers = get_all_customers()
    if request.method == 'POST':
        customer_id = request.form.get('customer_id')
        make = request.form.get('make')
        model = request.form.get('model')
        year = request.form.get('year')
        license_plate = request.form.get('license_plate')
        vin = request.form.get('vin')
        mileage = request.form.get('mileage')

        if not customer_id or not make or not model or not year or not license_plate:
            flash("Please fill in all required fields.", "warning")
            return render_template('vehicles/add_vehicle.html', customers=customers)

        if not validate_license_plate(license_plate):
            flash("Invalid license plate format.", "warning")
            return render_template('vehicles/add_vehicle.html', customers=customers)

        vehicle, err = create_vehicle(customer_id, make, model, year, license_plate, vin, mileage)
        if err:
            flash(err, "danger")
            return render_template('vehicles/add_vehicle.html', customers=customers)

        flash(f"Vehicle '{make} {model}' ({license_plate}) registered successfully!", "success")
        return redirect(url_for('vehicles.vehicle_list'))

    return render_template('vehicles/add_vehicle.html', customers=customers)

@vehicle_bp.route('/<int:vehicle_id>')
@login_required
def vehicle_details(vehicle_id):
    vehicle = get_vehicle_by_id(vehicle_id)
    if not vehicle:
        flash("Vehicle not found.", "danger")
        return redirect(url_for('vehicles.vehicle_list'))
    return render_template('vehicles/vehicle_details.html', vehicle=vehicle)

@vehicle_bp.route('/history/<int:vehicle_id>')
@login_required
def service_history(vehicle_id):
    vehicle = get_vehicle_by_id(vehicle_id)
    if not vehicle:
        flash("Vehicle not found.", "danger")
        return redirect(url_for('vehicles.vehicle_list'))
    return render_template('vehicles/service_history.html', vehicle=vehicle)

@vehicle_bp.route('/edit/<int:vehicle_id>', methods=['GET', 'POST'])
@login_required
def edit_vehicle(vehicle_id):
    vehicle = get_vehicle_by_id(vehicle_id)
    if not vehicle:
        flash("Vehicle not found.", "danger")
        return redirect(url_for('vehicles.vehicle_list'))

    customers = get_all_customers()
    if request.method == 'POST':
        make = request.form.get('make')
        model = request.form.get('model')
        year = request.form.get('year')
        license_plate = request.form.get('license_plate')
        vin = request.form.get('vin')
        mileage = request.form.get('mileage')

        if not make or not model or not year or not license_plate:
            flash("Please fill in all required fields.", "warning")
            return render_template('vehicles/edit_vehicle.html', vehicle=vehicle, customers=customers)

        v, err = update_vehicle(vehicle_id, make, model, year, license_plate, vin, mileage)
        if err:
            flash(err, "danger")
            return render_template('vehicles/edit_vehicle.html', vehicle=vehicle, customers=customers)

        flash(f"Vehicle '{make} {model}' updated successfully!", "success")
        return redirect(url_for('vehicles.vehicle_details', vehicle_id=vehicle_id))

    return render_template('vehicles/edit_vehicle.html', vehicle=vehicle, customers=customers)

@vehicle_bp.route('/delete/<int:vehicle_id>', methods=['POST'])
@login_required
def delete_vehicle_route(vehicle_id):
    success = delete_vehicle(vehicle_id)
    if success:
        flash("Vehicle deleted.", "info")
    else:
        flash("Failed to delete vehicle.", "danger")
    return redirect(url_for('vehicles.vehicle_list'))

