from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from services.customer_service import (
    get_all_customers, get_customer_by_id, create_customer, update_customer, delete_customer
)
from utils.validators import validate_phone, validate_email

customer_bp = Blueprint('customers', __name__, url_prefix='/customers')

@customer_bp.route('/')
@login_required
def customer_list():
    customers = get_all_customers()
    return render_template('customers/customer_list.html', customers=customers)

@customer_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_customer():
    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        email = request.form.get('email')
        address = request.form.get('address')

        if not name or not phone:
            flash("Name and Phone number are required.", "warning")
            return render_template('customers/add_customer.html')

        if not validate_phone(phone):
            flash("Invalid phone number format.", "warning")
            return render_template('customers/add_customer.html')

        if email and not validate_email(email):
            flash("Invalid email format.", "warning")
            return render_template('customers/add_customer.html')

        customer = create_customer(name, phone, email, address)
        flash(f"Customer '{customer.name}' added successfully!", "success")
        return redirect(url_for('customers.customer_list'))

    return render_template('customers/add_customer.html')

@customer_bp.route('/<int:customer_id>')
@login_required
def customer_details(customer_id):
    customer = get_customer_by_id(customer_id)
    if not customer:
        flash("Customer not found.", "danger")
        return redirect(url_for('customers.customer_list'))
    return render_template('customers/customer_details.html', customer=customer)

@customer_bp.route('/edit/<int:customer_id>', methods=['GET', 'POST'])
@login_required
def edit_customer(customer_id):
    customer = get_customer_by_id(customer_id)
    if not customer:
        flash("Customer not found.", "danger")
        return redirect(url_for('customers.customer_list'))

    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        email = request.form.get('email')
        address = request.form.get('address')

        update_customer(customer_id, name, phone, email, address)
        flash(f"Customer '{name}' updated successfully!", "success")
        return redirect(url_for('customers.customer_details', customer_id=customer_id))

    return render_template('customers/edit_customer.html', customer=customer)

@customer_bp.route('/delete/<int:customer_id>', methods=['POST'])
@login_required
def delete_customer_route(customer_id):
    success = delete_customer(customer_id)
    if success:
        flash("Customer deleted.", "info")
    else:
        flash("Failed to delete customer.", "danger")
    return redirect(url_for('customers.customer_list'))
