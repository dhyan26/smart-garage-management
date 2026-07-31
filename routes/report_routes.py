from flask import Blueprint, render_template
from flask_login import login_required
from services.report_service import (
    get_revenue_report_data, get_service_report_data, get_inventory_report_data
)

report_bp = Blueprint('reports', __name__, url_prefix='/reports')

@report_bp.route('/revenue')
@login_required
def revenue_report():
    invoices, summary = get_revenue_report_data()
    return render_template('reports/revenue_report.html', invoices=invoices, summary=summary)

@report_bp.route('/services')
@login_required
def service_report():
    services, status_counts = get_service_report_data()
    return render_template('reports/service_report.html', services=services, status_counts=status_counts)

@report_bp.route('/inventory')
@login_required
def inventory_report():
    inventory_items, low_stock, total_value = get_inventory_report_data()
    return render_template('reports/inventory_report.html', inventory_items=inventory_items, low_stock=low_stock, total_value=total_value)
