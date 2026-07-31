# 🚘 Smart Garage Management System

A comprehensive, enterprise-ready web application designed for modern auto repair shops and garage service centers. Built with Python (Flask), SQLite/SQL relational database, ReportLab PDF invoice engine, QR code job tracking tickets, interactive Chart.js analytics dashboard, and a full modular architecture.

---

## 🌟 Key Features

- **🔐 Authentication & Role-Based Access Control**
  - Secure login, registration, password recovery.
  - Role management (Admin, Manager, Mechanic, Front-Desk).

- **📊 Dynamic Analytics Dashboard**
  - Key Performance Indicators (KPIs): Total Revenue, Active Jobs, Pending Invoices, Inventory Alerts.
  - Interactive Chart.js charts for revenue trends, monthly service volume, and popular repairs.

- **👤 Customer & Vehicle Registry**
  - Customer directory with complete contact records.
  - Vehicle profile management with VIN, mileage, license plate tracking, and service history.

- **👨‍🔧 Mechanic Workload & Ticket Allocation**
  - Track mechanic availability, hourly rate, skill specializations, and assigned jobs.

- **🛠️ Service Job Cards & Real-Time Tracking**
  - Create and manage repair job cards (Pending -> In Progress -> Ready -> Completed).
  - Automatically calculate labor and parts cost.
  - Generate instant QR Code tickets for rapid mobile scanning.

- **📦 Real-Time Inventory & Stock Alerts**
  - Track spare parts, stock levels, minimum reorder thresholds.
  - Auto-deduct inventory quantities when parts are attached to completed repair jobs.

- **🧾 Automated PDF Invoice Generation**
  - Generate itemized billing invoices combining labor hours, parts used, tax, and discounts.
  - Export professional PDF invoices powered by ReportLab.

- **📈 Analytics & Custom Reports**
  - Revenue summary reports, service volume reports, and low-stock alerts.

- **⭐ Customer Feedback System**
  - Record customer ratings and satisfaction notes per job card.

---

## 🏗️ Project Architecture

```
smart-garage-management/
├── app.py                      # Flask Application Entry Point & Initialization
├── config.py                   # Environment Configuration Settings
├── requirements.txt            # Python Dependencies List
├── .env                        # Local Environment Variables
├── database/
│   └── garage.sql              # Relational SQL Database Schema & Sample Data
├── models/                     # SQLAlchemy Database Models
├── routes/                     # Modular Flask Blueprints (Auth, Dashboard, Customer, etc.)
├── services/                   # Business Logic Layer
├── utils/                      # PDF, QR, Email & Validation Helpers
├── static/                     # CSS, JS, Images, and Uploads
├── templates/                  # Jinja2 HTML Templates (Dashboard, Job Cards, Invoices)
├── tests/                      # Automated Pytest Suite
└── docs/                       # Project Documentation & Architecture Guides
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.9+
- Virtual environment tool (`venv` or `conda`)

### 2. Installation
```bash
# Clone or navigate to the project directory
cd d:/smart-garage-management

# Create and activate a virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Setup
The app automatically initializes the SQLite database (`garage.db`) with tables and default seed data upon first start. 

If you prefer to import raw SQL into MySQL or PostgreSQL, use `database/garage.sql`.

### 4. Running the Application
```bash
python app.py
```
Open your browser and visit: **`http://127.0.0.1:5000`**

### 🔑 Default Credentials
- **Admin Username**: `admin`
- **Password**: `admin123`

---

## 🧪 Running Automated Tests

```bash
pytest tests/
```

---

## 📄 License
Licensed under the MIT License.
