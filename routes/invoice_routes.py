from flask import Blueprint, render_template, redirect, url_for, flash, request, send_from_directory, current_app
from flask_login import login_required
from pathlib import Path
from services.invoice_service import (
    get_all_invoices, get_invoice_by_id, generate_invoice_for_service, update_payment_status
)
from services.service_service import get_service_by_id, get_all_services

invoice_bp = Blueprint('invoices', __name__, url_prefix='/invoices')

@invoice_bp.route('/')
@login_required
def invoice_list():
    invoices = get_all_invoices()
    return render_template('invoices/invoice_list.html', invoices=invoices)

@invoice_bp.route('/generate', methods=['GET', 'POST'])
@login_required
def generate_invoice():
    services = [s for s in get_all_services() if s.status in ['Ready', 'Completed']]
    
    if request.method == 'POST':
        service_id = request.form.get('service_id')
        tax_rate = request.form.get('tax_rate', 8.0)
        discount_amount = request.form.get('discount_amount', 0.0)
        payment_method = request.form.get('payment_method', 'Cash')

        if not service_id:
            flash("Please select a completed service job.", "warning")
            return render_template('invoices/generate_invoice.html', services=services)

        invoice, err = generate_invoice_for_service(service_id, tax_rate, discount_amount, payment_method)
        if err and not invoice:
            flash(err, "danger")
            return render_template('invoices/generate_invoice.html', services=services)

        flash(f"Invoice #INV-{invoice.id:05d} generated successfully!", "success")
        return redirect(url_for('invoices.invoice_view', invoice_id=invoice.id))

    return render_template('invoices/generate_invoice.html', services=services)

@invoice_bp.route('/view/<int:invoice_id>')
@login_required
def invoice_view(invoice_id):
    invoice = get_invoice_by_id(invoice_id)
    if not invoice:
        flash("Invoice not found.", "danger")
        return redirect(url_for('invoices.invoice_list'))
    return render_template('invoices/invoice_view.html', invoice=invoice)

@invoice_bp.route('/update-status/<int:invoice_id>', methods=['POST'])
@login_required
def update_status_route(invoice_id):
    payment_status = request.form.get('payment_status')
    payment_method = request.form.get('payment_method')
    invoice = update_payment_status(invoice_id, payment_status, payment_method)
    if invoice:
        flash(f"Invoice #{invoice.id} marked as '{payment_status}'.", "success")
    else:
        flash("Invoice update failed.", "danger")
    return redirect(url_for('invoices.invoice_view', invoice_id=invoice_id))

@invoice_bp.route('/download/<int:invoice_id>')
@login_required
def download_pdf(invoice_id):
    invoice = get_invoice_by_id(invoice_id)
    if not invoice or not invoice.pdf_path:
        flash("PDF not available.", "danger")
        return redirect(url_for('invoices.invoice_list'))
    
    uploads_dir = Path(current_app.config['BASE_DIR']) / 'static' / 'uploads' / 'invoices'
    filename = Path(invoice.pdf_path).name
    return send_from_directory(uploads_dir, filename, as_attachment=True)
