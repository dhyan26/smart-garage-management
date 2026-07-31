import os
from pathlib import Path
from flask import Flask, render_template, request
from flask_login import LoginManager
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from config import config_by_name
from models import db
from models.user import User
from models.customer import Customer
from models.vehicle import Vehicle
from models.mechanic import Mechanic
from models.inventory import Inventory
from models.service import Service, ServicePart
from models.invoice import Invoice
from models.feedback import Feedback

from utils.helpers import format_currency, format_date, format_datetime, status_badge_class

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Ensure upload directories exist
    upload_base = Path(app.config['UPLOAD_FOLDER'])
    os.makedirs(upload_base / 'invoices', exist_ok=True)
    os.makedirs(upload_base / 'vehicle_photos', exist_ok=True)
    os.makedirs(upload_base / 'documents', exist_ok=True)
    os.makedirs(upload_base / 'qrs', exist_ok=True)

    # Initialize extensions
    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Context processors & template filters
    @app.template_filter('currency')
    def currency_filter(val):
        return format_currency(val)

    @app.template_filter('date')
    def date_filter(dt):
        return format_date(dt)

    @app.template_filter('datetime')
    def datetime_filter(dt):
        return format_datetime(dt)

    @app.template_filter('badge_class')
    def badge_class_filter(status):
        return status_badge_class(status)

    # Register Blueprints
    from routes.auth_routes import auth_bp
    from routes.dashboard_routes import dashboard_bp
    from routes.customer_routes import customer_bp
    from routes.vehicle_routes import vehicle_bp
    from routes.mechanic_routes import mechanic_bp
    from routes.service_routes import service_bp
    from routes.inventory_routes import inventory_bp
    from routes.invoice_routes import invoice_bp
    from routes.report_routes import report_bp
    from routes.feedback_routes import feedback_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(vehicle_bp)
    app.register_blueprint(mechanic_bp)
    app.register_blueprint(service_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(invoice_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(feedback_bp)

    # Top-level auth aliases
    @app.route('/login', methods=['GET', 'POST'])
    def root_login():
        from routes.auth_routes import login
        return login()

    @app.route('/register', methods=['GET', 'POST'])
    def root_register():
        from routes.auth_routes import register
        return register()

    @app.route('/logout')
    def root_logout():
        from routes.auth_routes import logout
        return logout()

    # Error handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('layouts/404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('layouts/500.html'), 500

    # Auto-create tables & seed default admin
    with app.app_context():
        db.create_all()
        seed_initial_data()

    return app

def seed_initial_data():
    # Seed default admin user
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', email='admin@smartgarage.in', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)

    # Seed sample mechanics
    if Mechanic.query.count() == 0:
        mech1 = Mechanic(name='Rajesh Kumar', phone='+91 98765 12345', specialization='Engine Overhaul & Tuning', status='Available', hourly_rate=450.00)
        mech2 = Mechanic(name='Suresh Sharma', phone='+91 98123 45678', specialization='Brake Systems & Suspension', status='Available', hourly_rate=350.00)
        mech3 = Mechanic(name='Amit Patel', phone='+91 97654 32109', specialization='Electrical & ECU Diagnostics', status='Available', hourly_rate=400.00)
        db.session.add_all([mech1, mech2, mech3])

    # Seed sample inventory
    if Inventory.query.count() == 0:
        p1 = Inventory(part_name='Castrol Magnatec 5W-30 (3.5L)', part_number='OIL-CAS-5W30', category='Fluids', quantity=25, min_stock_level=10, unit_price=1850.00, supplier='Castrol India')
        p2 = Inventory(part_name='Elofic Premium Oil Filter', part_number='FLT-ELO-001', category='Filters', quantity=40, min_stock_level=15, unit_price=280.00, supplier='Elofic Auto')
        p3 = Inventory(part_name='TVS Girling Front Brake Pads', part_number='BRK-TVS-F01', category='Brakes', quantity=4, min_stock_level=10, unit_price=1450.00, supplier='TVS Sundaram')
        p4 = Inventory(part_name='Exide Matrix Red 12V Battery', part_number='BAT-EXI-35AH', category='Electrical', quantity=3, min_stock_level=5, unit_price=4200.00, supplier='Exide Industries')
        p5 = Inventory(part_name='Bosch Air Filter Element', part_number='FLT-BOS-102', category='Filters', quantity=18, min_stock_level=8, unit_price=350.00, supplier='Bosch India')
        db.session.add_all([p1, p2, p3, p4, p5])

    # Seed sample customer and vehicle if empty
    if Customer.query.count() == 0:
        c1 = Customer(name='Rahul Verma', phone='+91 99887 76655', email='rahul.verma@example.in', address='Flat 402, MG Road, Bengaluru, Karnataka')
        db.session.add(c1)
        db.session.commit()
        
        v1 = Vehicle(customer_id=c1.id, make='Maruti Suzuki', model='Swift ZXi', year=2022, license_plate='KA-01-MJ-4567', vin='MA3EWB1S000123456', mileage=24500)
        db.session.add(v1)

    db.session.commit()

app = create_app(os.getenv('FLASK_ENV', 'development'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
