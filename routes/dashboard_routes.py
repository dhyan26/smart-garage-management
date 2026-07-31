from flask import Blueprint, render_template
from flask_login import login_required
from services.report_service import get_dashboard_summary
from services.notification_service import get_system_notifications
from models.service import Service

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def index():
    summary = get_dashboard_summary()
    notifications = get_system_notifications()
    recent_services = Service.query.order_by(Service.created_at.desc()).limit(5).all()
    return render_template(
        'dashboard/dashboard.html',
        summary=summary,
        notifications=notifications,
        recent_services=recent_services
    )
