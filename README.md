# 🏥 Hospital Patient Analytics System

A production-ready, enterprise-grade **Hospital Patient Analytics System** built with **Python 3.12+**, **Streamlit**, **SQLAlchemy**, **SQLite/PostgreSQL**, **Plotly**, **Scikit-Learn**, and **FastAPI**.

![License](https://img.shields.io/badge/License-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.12%2B-green.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-red.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110-teal.svg)

---

## 🌟 Key Features

### 🔐 1. Authentication & RBAC
- Role-Based Access Control (Admin, Doctor, Receptionist, Accountant).
- Password hashing with SHA-256 / bcrypt and security audit logging.
- **Default Credentials:**
  - **Admin**: `username: admin` | `password: admin123`
  - **Doctor**: `username: doctor1` | `password: doc123`
  - **Receptionist**: `username: reception` | `password: rec123`
  - **Accountant**: `username: billing` | `password: bill123`

### 📊 2. Executive Dashboard & Visual Analytics
- Real-time KPIs: Total Patients, Active Admissions, Total Revenue, Available Beds, ICU Occupancy %, Readmission Rate %.
- **14+ Interactive Charts**: Line, Bar, Pie, Heatmap, Scatter Plot, Treemap, Sunburst, Histogram, Box Plot, Area Chart, Gauge Chart, Funnel Chart, Radar Chart.

### 👨‍👩‍👧‍👦 3. Patient & Clinical Management
- Full patient CRUD with search, multi-column filters, and paginated directory.
- Digital QR Code Health ID Card generator for instant scan.
- In-Patient Ward Bed Grid layout visualizer.
- Token Queue Management for appointment scheduling.

### 💳 4. Financial Invoicing & Pharmacy
- Itemized invoicing (Consultation, Room, Medicines, Lab, Operation, Discount, 18% GST, Insurance Claim).
- Instant downloadable PDF Invoices & Receipts (`reportlab`).
- Pharmacy inventory with low-stock alerts and Code128 Barcode Label generator.

### 🤖 5. Machine Learning Predictive Suite
- **30-Day Readmission Classifier** (`RandomForestClassifier`).
- **Length of Stay (LOS) Estimator** (`RandomForestRegressor`).
- **Chronic Disease Risk Classifier** (`GradientBoostingClassifier`).
- Evaluation tab showing Accuracy, Precision, Recall, F1 Score, ROC AUC, and Feature Importance plots.

### 📄 6. Reports & Bonus Capabilities
- Executive PDF, multi-tab Excel (.xlsx), and CSV exports.
- **AI Health Assistant Chatbot** widget for symptom guidance.
- **REST API** backend (`api/main.py`) powered by FastAPI.
- **Containerized Deployment** (`Dockerfile` & `docker-compose.yml`).
- Automated test suite (`pytest tests/`).

---

## 📁 Repository Structure

```text
hospital_patient_analytics/
│
├── app.py                      # Main Streamlit web application & layout router
├── config.py                   # System configuration & environment variables
├── requirements.txt             # Python dependencies
├── Dockerfile                   # Docker build instructions
├── docker-compose.yml           # Multi-container compose configuration
│
├── database/                   # Database Layer
│   ├── models.py                # 20 SQLAlchemy ORM entities with indexes & constraints
│   ├── schema.sql               # Pure SQL DDL schema
│   ├── database.py              # Engine setup & raw SQL analytics helpers
│   └── seed.py                  # Seed script populating 1,000+ realistic records
│
├── pages/                      # Streamlit Application Modules
│   ├── dashboard.py             # Executive KPI & real-time operational dashboard
│   ├── patients.py              # Patient directory, registration, QR card & filters
│   ├── doctors.py               # Doctor profiles, schedule & performance radar
│   ├── appointments.py          # Appointment booking & token queue manager
│   ├── admissions.py            # Ward bed matrix & in-patient roster
│   ├── billing.py               # Invoicing & PDF receipt generator
│   ├── pharmacy.py              # Drug inventory, low-stock alerts & barcode generator
│   ├── laboratory.py            # Diagnostic test logs & review status
│   ├── analytics.py             # Business intelligence & multi-domain charts
│   ├── ml_predictions.py       # Clinical ML predictive tools & metrics
│   ├── reports.py               # Multi-format report builder (PDF, Excel, CSV)
│   └── settings.py              # User RBAC, audit log viewer & database backup
│
├── ml/                         # Machine Learning Module
│   ├── train.py                 # Training pipeline for ML models
│   ├── predict.py               # Real-time inference wrappers
│   └── models/                  # Serialized joblib artifacts
│
├── utils/                      # Helper & Utility Functions
│   ├── auth.py                  # Authentication & RBAC guard
│   ├── charts.py                # Plotly & Altair chart components
│   ├── export.py                # PDF & Excel export generators
│   ├── validation.py            # Input validation & outlier detection
│   └── helpers.py               # QR/Barcode generators & AI Chatbot
│
├── api/                        # REST API Integration
│   └── main.py                  # FastAPI server endpoints
│
├── tests/                      # Testing Suite
│   └── test_system.py           # Pytest integration & unit test cases
│
└── assets/                     # Visual Assets & Styling
    └── css/
        └── style.css            # Dark mode glassmorphism stylesheet
```

---

## 🚀 Quick Start Guide

### 1. Installation
```bash
# Clone repository
cd "Hospital Patient Analytics"

# Install Python requirements
pip install -r requirements.txt
```

### 2. Database & ML Initialization
```bash
# Initialize and seed database with 1,000+ records
python -m database.seed

# Train & serialize ML predictive models
python ml/train.py
```

### 3. Launch Streamlit Web Application
```bash
streamlit run app.py
```
*Access the web app at: `http://localhost:8501`*

### 4. Launch REST API Server (Optional)
```bash
uvicorn api.main:app --reload --port 8000
```
*Access API Interactive Docs (Swagger UI) at: `http://localhost:8000/docs`*

### 5. Run Test Suite
```bash
pytest tests/
```

---

## 🐳 Docker Deployment

```bash
# Build and run containerized application
docker-compose up --build
```
- **Streamlit App**: `http://localhost:8501`
- **FastAPI Endpoint**: `http://localhost:8000`

---

## 🔒 License
This project is released under the **MIT License**.
