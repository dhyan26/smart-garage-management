-- Smart Garage Management System Database Schema
-- Compatible with SQLite, MySQL, and PostgreSQL

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'staff', -- admin, staff, mechanic
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(120),
    address TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    make VARCHAR(50) NOT NULL,
    model VARCHAR(50) NOT NULL,
    year INTEGER NOT NULL,
    license_plate VARCHAR(20) UNIQUE NOT NULL,
    vin VARCHAR(50) UNIQUE,
    mileage INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS mechanics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    specialization VARCHAR(100) DEFAULT 'General Maintenance',
    status VARCHAR(20) DEFAULT 'Available', -- Available, Busy, On Leave
    hourly_rate DECIMAL(10, 2) DEFAULT 45.00,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    part_name VARCHAR(100) NOT NULL,
    part_number VARCHAR(50) UNIQUE NOT NULL,
    category VARCHAR(50) DEFAULT 'General',
    quantity INTEGER DEFAULT 0,
    min_stock_level INTEGER DEFAULT 5,
    unit_price DECIMAL(10, 2) NOT NULL,
    supplier VARCHAR(100),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS services (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id INTEGER NOT NULL,
    mechanic_id INTEGER,
    service_type VARCHAR(100) NOT NULL,
    description TEXT,
    status VARCHAR(30) DEFAULT 'Pending', -- Pending, In Progress, Ready, Completed, Cancelled
    labor_hours DECIMAL(5, 2) DEFAULT 0.00,
    estimated_cost DECIMAL(10, 2) DEFAULT 0.00,
    actual_cost DECIMAL(10, 2) DEFAULT 0.00,
    qr_code_path VARCHAR(255),
    start_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    completion_date DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles (id) ON DELETE CASCADE,
    FOREIGN KEY (mechanic_id) REFERENCES mechanics (id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS service_parts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_id INTEGER NOT NULL,
    inventory_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    unit_price DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (service_id) REFERENCES services (id) ON DELETE CASCADE,
    FOREIGN KEY (inventory_id) REFERENCES inventory (id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_id INTEGER UNIQUE NOT NULL,
    customer_id INTEGER NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    tax_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    discount_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    final_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    payment_status VARCHAR(20) DEFAULT 'Unpaid', -- Unpaid, Paid, Partial
    payment_method VARCHAR(50) DEFAULT 'Cash', -- Cash, Card, Bank Transfer, UPI
    pdf_path VARCHAR(255),
    invoice_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (service_id) REFERENCES services (id) ON DELETE CASCADE,
    FOREIGN KEY (customer_id) REFERENCES customers (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_id INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,
    rating INTEGER CHECK(rating >= 1 AND rating <= 5),
    comments TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (service_id) REFERENCES services (id) ON DELETE CASCADE,
    FOREIGN KEY (customer_id) REFERENCES customers (id) ON DELETE CASCADE
);

-- Initial Seed Data
INSERT OR IGNORE INTO users (id, username, email, password_hash, role) VALUES 
(1, 'admin', 'admin@smartgarage.com', 'pbkdf2:sha256:260000$Q9N6T09m$1b7e056d6d45e45c4323c21a4f3bd6888ee3d3b76cf517d69288e2c60c6d23fb', 'admin');

INSERT OR IGNORE INTO mechanics (id, name, phone, specialization, status, hourly_rate) VALUES 
(1, 'Alex Miller', '+1-555-0192', 'Engine Diagnostics & Tuning', 'Available', 55.00),
(2, 'David Chen', '+1-555-0143', 'Brake Systems & Suspension', 'Busy', 48.00),
(3, 'Sarah Jenkins', '+1-555-0188', 'Electrical & Battery Systems', 'Available', 50.00);

INSERT OR IGNORE INTO inventory (id, part_name, part_number, category, quantity, min_stock_level, unit_price, supplier) VALUES 
(1, 'Synthetic Motor Oil 5W-30 (5L)', 'OIL-SYN-5W30', 'Fluids', 25, 10, 42.50, 'Apex Lubricants'),
(2, 'Premium Oil Filter', 'FLT-OIL-001', 'Filters', 40, 15, 12.00, 'Bosch Autoparts'),
(3, 'Ceramic Brake Pads (Front)', 'BRK-PAD-F01', 'Brakes', 8, 10, 65.00, 'Brembo Supply'),
(4, 'Heavy Duty 12V Battery', 'BAT-12V-70AH', 'Electrical', 4, 5, 120.00, 'Varta Batteries'),
(5, 'Air Filter Element', 'FLT-AIR-102', 'Filters', 18, 8, 18.50, 'Bosch Autoparts');
