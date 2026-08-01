import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Date, Text, ForeignKey, Enum, Index
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    role = Column(String(30), nullable=False, default="Receptionist") # Admin, Doctor, Receptionist, Accountant
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    doctor_profile = relationship("Doctor", back_populates="user", uselist=False)
    audit_logs = relationship("AuditLog", back_populates="user")

class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    code = Column(String(20), unique=True, nullable=False)
    description = Column(Text, nullable=True)

    doctors = relationship("Doctor", back_populates="department")

class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    qualification = Column(String(150), nullable=False)
    experience_years = Column(Integer, default=0)
    contact_number = Column(String(20), nullable=False)
    email = Column(String(100), nullable=False)
    consultation_fee = Column(Float, default=500.0)
    rating = Column(Float, default=4.5)
    is_available = Column(Boolean, default=True)

    user = relationship("User", back_populates="doctor_profile")
    department = relationship("Department", back_populates="doctors")
    appointments = relationship("Appointment", back_populates="doctor")
    admissions = relationship("Admission", back_populates="doctor")

class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    patient_code = Column(String(30), unique=True, nullable=False, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(15), nullable=False) # Male, Female, Other
    date_of_birth = Column(Date, nullable=False)
    blood_group = Column(String(10), nullable=False)
    phone = Column(String(20), nullable=False, index=True)
    email = Column(String(100), nullable=True)
    address = Column(String(255), nullable=True)
    city = Column(String(50), nullable=False)
    state = Column(String(50), nullable=False)
    pin_code = Column(String(10), nullable=True)
    emergency_contact = Column(String(20), nullable=True)
    insurance_provider = Column(String(100), nullable=True)
    insurance_number = Column(String(50), nullable=True)
    medical_history = Column(Text, nullable=True)
    allergies = Column(Text, nullable=True)
    current_medications = Column(Text, nullable=True)
    admission_date = Column(Date, nullable=True)
    discharge_date = Column(Date, nullable=True)
    status = Column(String(30), default="Registered") # Registered, Admitted, Discharged, Outpatient
    photo_path = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    appointments = relationship("Appointment", back_populates="patient")
    admissions = relationship("Admission", back_populates="patient")
    bills = relationship("Bill", back_populates="patient")
    lab_tests = relationship("LaboratoryTest", back_populates="patient")

class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String(20), unique=True, nullable=False)
    room_type = Column(String(50), nullable=False) # General, Private, Semi-Private, ICU
    ward_name = Column(String(50), nullable=False)
    floor = Column(Integer, default=1)
    price_per_day = Column(Float, nullable=False, default=1500.0)

    beds = relationship("Bed", back_populates="room")

class Bed(Base):
    __tablename__ = "beds"

    id = Column(Integer, primary_key=True, index=True)
    bed_number = Column(String(20), nullable=False)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    status = Column(String(30), default="Available") # Available, Occupied, Maintenance, Cleaning
    is_icu = Column(Boolean, default=False)

    room = relationship("Room", back_populates="beds")
    admissions = relationship("Admission", back_populates="bed")

class Admission(Base):
    __tablename__ = "admissions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False)
    bed_id = Column(Integer, ForeignKey("beds.id"), nullable=False)
    admission_date = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    expected_discharge_date = Column(DateTime, nullable=True)
    actual_discharge_date = Column(DateTime, nullable=True)
    admission_type = Column(String(30), default="Normal") # Emergency, Normal, Operation, Transfer
    status = Column(String(30), default="Admitted") # Admitted, Discharged, Transferred
    reason = Column(Text, nullable=True)
    readmitted = Column(Boolean, default=False)

    patient = relationship("Patient", back_populates="admissions")
    doctor = relationship("Doctor", back_populates="admissions")
    bed = relationship("Bed", back_populates="admissions")
    bills = relationship("Bill", back_populates="admission")
    discharge_record = relationship("Discharge", back_populates="admission", uselist=False)

class Discharge(Base):
    __tablename__ = "discharges"

    id = Column(Integer, primary_key=True, index=True)
    admission_id = Column(Integer, ForeignKey("admissions.id"), nullable=False)
    discharge_date = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    discharge_summary = Column(Text, nullable=True)
    doctor_advice = Column(Text, nullable=True)
    follow_up_date = Column(Date, nullable=True)

    admission = relationship("Admission", back_populates="discharge_record")

class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False)
    appointment_date = Column(Date, nullable=False)
    time_slot = Column(String(30), nullable=False) # e.g. "10:00 AM - 10:30 AM"
    token_number = Column(Integer, nullable=False)
    visit_type = Column(String(30), default="Consultation") # Consultation, Follow-up, Routine
    status = Column(String(30), default="Scheduled") # Scheduled, Completed, Cancelled, No-Show
    reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    patient = relationship("Patient", back_populates="appointments")
    doctor = relationship("Doctor", back_populates="appointments")

class Medicine(Base):
    __tablename__ = "medicines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    barcode = Column(String(50), unique=True, nullable=True)
    category = Column(String(50), nullable=False)
    unit_price_purchase = Column(Float, nullable=False)
    unit_price_selling = Column(Float, nullable=False)
    stock_quantity = Column(Integer, default=0)
    reorder_level = Column(Integer, default=20)
    expiry_date = Column(Date, nullable=False)
    supplier_name = Column(String(100), nullable=True)

class LaboratoryTest(Base):
    __tablename__ = "laboratory_tests"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False)
    test_name = Column(String(100), nullable=False) # Blood Test, X-Ray, MRI, CT Scan, Urine Test
    test_category = Column(String(50), nullable=False)
    test_date = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(String(30), default="Pending") # Pending, Completed, Reviewed
    result_summary = Column(Text, nullable=True)
    report_file_path = Column(String(255), nullable=True)
    reviewed_by_doctor = Column(Boolean, default=False)

    patient = relationship("Patient", back_populates="lab_tests")

class Bill(Base):
    __tablename__ = "bills"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    admission_id = Column(Integer, ForeignKey("admissions.id"), nullable=True)
    bill_date = Column(DateTime, default=datetime.datetime.utcnow)
    consultation_fee = Column(Float, default=0.0)
    medicine_charges = Column(Float, default=0.0)
    lab_charges = Column(Float, default=0.0)
    room_charges = Column(Float, default=0.0)
    operation_charges = Column(Float, default=0.0)
    discount_amount = Column(Float, default=0.0)
    insurance_coverage = Column(Float, default=0.0)
    gst_rate = Column(Float, default=18.0) # 18% GST
    total_amount = Column(Float, nullable=False)
    net_payable = Column(Float, nullable=False)
    payment_status = Column(String(30), default="Pending") # Paid, Pending, Partially Paid, Refunded

    patient = relationship("Patient", back_populates="bills")
    admission = relationship("Admission", back_populates="bills")
    payments = relationship("Payment", back_populates="bill")

class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    bill_id = Column(Integer, ForeignKey("bills.id"), nullable=False)
    payment_date = Column(DateTime, default=datetime.datetime.utcnow)
    amount_paid = Column(Float, nullable=False)
    payment_mode = Column(String(30), default="Cash") # Cash, Credit Card, Insurance, UPI, Net Banking
    transaction_id = Column(String(100), nullable=True)
    status = Column(String(30), default="Completed")

    bill = relationship("Bill", back_populates="payments")

class Disease(Base):
    __tablename__ = "diseases"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    category = Column(String(50), nullable=False)
    severity = Column(String(30), default="Moderate") # Mild, Moderate, Severe, Critical

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    target_entity = Column(String(50), nullable=False)
    details = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="audit_logs")

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    recipient_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    title = Column(String(100), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(30), default="General") # LowStock, Appointment, Payment, Alert
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

# Indices for High-Performance Queries
Index("idx_patient_name", Patient.first_name, Patient.last_name)
Index("idx_appointment_date_doc", Appointment.appointment_date, Appointment.doctor_id)
Index("idx_admission_status", Admission.status)
Index("idx_bill_status", Bill.payment_status)
