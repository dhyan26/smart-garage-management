from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from services.mechanic_service import (
    get_all_mechanics, get_mechanic_by_id, create_mechanic, update_mechanic, delete_mechanic
)

mechanic_bp = Blueprint('mechanics', __name__, url_prefix='/mechanics')

@mechanic_bp.route('/')
@login_required
def mechanic_list():
    mechanics = get_all_mechanics()
    return render_template('mechanics/mechanic_list.html', mechanics=mechanics)

@mechanic_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_mechanic():
    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        specialization = request.form.get('specialization')
        status = request.form.get('status', 'Available')
        hourly_rate = request.form.get('hourly_rate', 45.0)

        if not name or not phone:
            flash("Name and Phone number are required.", "warning")
            return render_template('mechanics/add_mechanic.html')

        mechanic = create_mechanic(name, phone, specialization, status, hourly_rate)
        flash(f"Mechanic '{mechanic.name}' added to roster!", "success")
        return redirect(url_for('mechanics.mechanic_list'))

    return render_template('mechanics/add_mechanic.html')

@mechanic_bp.route('/<int:mechanic_id>')
@login_required
def mechanic_details(mechanic_id):
    mechanic = get_mechanic_by_id(mechanic_id)
    if not mechanic:
        flash("Mechanic not found.", "danger")
        return redirect(url_for('mechanics.mechanic_list'))
    return render_template('mechanics/mechanic_details.html', mechanic=mechanic)

@mechanic_bp.route('/edit/<int:mechanic_id>', methods=['GET', 'POST'])
@login_required
def edit_mechanic(mechanic_id):
    mechanic = get_mechanic_by_id(mechanic_id)
    if not mechanic:
        flash("Mechanic not found.", "danger")
        return redirect(url_for('mechanics.mechanic_list'))

    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        specialization = request.form.get('specialization')
        status = request.form.get('status', 'Available')
        hourly_rate = request.form.get('hourly_rate', 45.0)

        if not name or not phone:
            flash("Name and Phone number are required.", "warning")
            return render_template('mechanics/edit_mechanic.html', mechanic=mechanic)

        update_mechanic(mechanic_id, name, phone, specialization, status, hourly_rate)
        flash(f"Mechanic '{name}' updated successfully!", "success")
        return redirect(url_for('mechanics.mechanic_details', mechanic_id=mechanic_id))

    return render_template('mechanics/edit_mechanic.html', mechanic=mechanic)

@mechanic_bp.route('/delete/<int:mechanic_id>', methods=['POST'])
@login_required
def delete_mechanic_route(mechanic_id):
    success = delete_mechanic(mechanic_id)
    if success:
        flash("Mechanic deleted from roster.", "info")
    else:
        flash("Failed to delete mechanic.", "danger")
    return redirect(url_for('mechanics.mechanic_list'))

