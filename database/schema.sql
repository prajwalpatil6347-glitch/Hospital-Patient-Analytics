-- Hospital Patient Analytics System - SQL Database DDL Schema

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    role VARCHAR(30) NOT NULL DEFAULT 'Receptionist',
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) UNIQUE NOT NULL,
    code VARCHAR(20) UNIQUE NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS doctors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    department_id INTEGER NOT NULL REFERENCES departments(id),
    qualification VARCHAR(150) NOT NULL,
    experience_years INTEGER DEFAULT 0,
    contact_number VARCHAR(20) NOT NULL,
    email VARCHAR(100) NOT NULL,
    consultation_fee FLOAT DEFAULT 500.0,
    rating FLOAT DEFAULT 4.5,
    is_available BOOLEAN DEFAULT 1
);

CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_code VARCHAR(30) UNIQUE NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    age INTEGER NOT NULL,
    gender VARCHAR(15) NOT NULL,
    date_of_birth DATE NOT NULL,
    blood_group VARCHAR(10) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(100),
    address VARCHAR(255),
    city VARCHAR(50) NOT NULL,
    state VARCHAR(50) NOT NULL,
    pin_code VARCHAR(10),
    emergency_contact VARCHAR(20),
    insurance_provider VARCHAR(100),
    insurance_number VARCHAR(50),
    medical_history TEXT,
    allergies TEXT,
    current_medications TEXT,
    admission_date DATE,
    discharge_date DATE,
    status VARCHAR(30) DEFAULT 'Registered',
    photo_path VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_number VARCHAR(20) UNIQUE NOT NULL,
    room_type VARCHAR(50) NOT NULL,
    ward_name VARCHAR(50) NOT NULL,
    floor INTEGER DEFAULT 1,
    price_per_day FLOAT DEFAULT 1500.0
);

CREATE TABLE IF NOT EXISTS beds (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bed_number VARCHAR(20) NOT NULL,
    room_id INTEGER NOT NULL REFERENCES rooms(id),
    status VARCHAR(30) DEFAULT 'Available',
    is_icu BOOLEAN DEFAULT 0
);

CREATE TABLE IF NOT EXISTS admissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL REFERENCES patients(id),
    doctor_id INTEGER NOT NULL REFERENCES doctors(id),
    bed_id INTEGER NOT NULL REFERENCES beds(id),
    admission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expected_discharge_date TIMESTAMP,
    actual_discharge_date TIMESTAMP,
    admission_type VARCHAR(30) DEFAULT 'Normal',
    status VARCHAR(30) DEFAULT 'Admitted',
    reason TEXT,
    readmitted BOOLEAN DEFAULT 0
);

CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL REFERENCES patients(id),
    doctor_id INTEGER NOT NULL REFERENCES doctors(id),
    appointment_date DATE NOT NULL,
    time_slot VARCHAR(30) NOT NULL,
    token_number INTEGER NOT NULL,
    visit_type VARCHAR(30) DEFAULT 'Consultation',
    status VARCHAR(30) DEFAULT 'Scheduled',
    reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS medicines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(150) NOT NULL,
    barcode VARCHAR(50) UNIQUE,
    category VARCHAR(50) NOT NULL,
    unit_price_purchase FLOAT NOT NULL,
    unit_price_selling FLOAT NOT NULL,
    stock_quantity INTEGER DEFAULT 0,
    reorder_level INTEGER DEFAULT 20,
    expiry_date DATE NOT NULL,
    supplier_name VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS laboratory_tests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL REFERENCES patients(id),
    doctor_id INTEGER NOT NULL REFERENCES doctors(id),
    test_name VARCHAR(100) NOT NULL,
    test_category VARCHAR(50) NOT NULL,
    test_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(30) DEFAULT 'Pending',
    result_summary TEXT,
    report_file_path VARCHAR(255),
    reviewed_by_doctor BOOLEAN DEFAULT 0
);

CREATE TABLE IF NOT EXISTS bills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL REFERENCES patients(id),
    admission_id INTEGER REFERENCES admissions(id),
    bill_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    consultation_fee FLOAT DEFAULT 0.0,
    medicine_charges FLOAT DEFAULT 0.0,
    lab_charges FLOAT DEFAULT 0.0,
    room_charges FLOAT DEFAULT 0.0,
    operation_charges FLOAT DEFAULT 0.0,
    discount_amount FLOAT DEFAULT 0.0,
    insurance_coverage FLOAT DEFAULT 0.0,
    gst_rate FLOAT DEFAULT 18.0,
    total_amount FLOAT NOT NULL,
    net_payable FLOAT NOT NULL,
    payment_status VARCHAR(30) DEFAULT 'Pending'
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bill_id INTEGER NOT NULL REFERENCES bills(id),
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    amount_paid FLOAT NOT NULL,
    payment_mode VARCHAR(30) DEFAULT 'Cash',
    transaction_id VARCHAR(100),
    status VARCHAR(30) DEFAULT 'Completed'
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    target_entity VARCHAR(50) NOT NULL,
    details TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    recipient_user_id INTEGER REFERENCES users(id),
    title VARCHAR(100) NOT NULL,
    message TEXT NOT NULL,
    category VARCHAR(30) DEFAULT 'General',
    is_read BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Performance Indexes
CREATE INDEX IF NOT EXISTS idx_patients_phone ON patients(phone);
CREATE INDEX IF NOT EXISTS idx_patients_code ON patients(patient_code);
CREATE INDEX IF NOT EXISTS idx_appointments_date_doc ON appointments(appointment_date, doctor_id);
CREATE INDEX IF NOT EXISTS idx_admissions_status ON admissions(status);
CREATE INDEX IF NOT EXISTS idx_bills_status ON bills(payment_status);
