from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from models import db
from models.feedback import Feedback
from models.service import Service

feedback_bp = Blueprint('feedback', __name__, url_prefix='/feedback')

@feedback_bp.route('/')
@login_required
def feedback_list():
    feedbacks = Feedback.query.order_by(Feedback.created_at.desc()).all()
    return render_template('feedback/feedback_list.html', feedbacks=feedbacks)

@feedback_bp.route('/submit/<int:service_id>', methods=['GET', 'POST'])
def feedback_form(service_id):
    service = Service.query.get(service_id)
    if not service:
        flash("Service record not found.", "danger")
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        rating = request.form.get('rating', 5)
        comments = request.form.get('comments')

        fb = Feedback(
            service_id=service_id,
            customer_id=service.vehicle.customer_id,
            rating=int(rating),
            comments=comments
        )
        db.session.add(fb)
        db.session.commit()
        flash("Thank you for your feedback!", "success")
        return redirect(url_for('services.service_status', service_id=service_id))

    return render_template('feedback/feedback_form.html', service=service)
