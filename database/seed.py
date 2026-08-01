import os
import sys
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import datetime
import random
import hashlib
from sqlalchemy.orm import Session
from database.database import engine, init_db, SessionLocal
from database.models import (
    User, Department, Doctor, Patient, Room, Bed, Admission, Discharge,
    Appointment, Medicine, LaboratoryTest, Bill, Payment, Disease, AuditLog, Notification
)

def hash_pw(password: str) -> str:
    """Hash password using SHA-256 with static salt for deterministic seed."""
    return hashlib.sha256(f"salt_2026_{password}".encode('utf-8')).hexdigest()

def seed_database():
    init_db()
    db: Session = SessionLocal()

    # Check if data exists
    if db.query(User).count() > 0:
        print("Database already seeded.")
        db.close()
        return

    print("Seeding database with realistic healthcare data...")

    # 1. Users & RBAC
    users_data = [
        User(username="admin", password_hash=hash_pw("admin123"), full_name="Dr. Eleanor Vance (Admin)", email="admin@hospital.org", role="Admin"),
        User(username="doctor1", password_hash=hash_pw("doc123"), full_name="Dr. Marcus Thorne", email="m.thorne@hospital.org", role="Doctor"),
        User(username="doctor2", password_hash=hash_pw("doc123"), full_name="Dr. Sophia Chen", email="s.chen@hospital.org", role="Doctor"),
        User(username="doctor3", password_hash=hash_pw("doc123"), full_name="Dr. Rajesh Patel", email="r.patel@hospital.org", role="Doctor"),
        User(username="reception", password_hash=hash_pw("rec123"), full_name="Clara Oswald", email="reception@hospital.org", role="Receptionist"),
        User(username="billing", password_hash=hash_pw("bill123"), full_name="Arthur Pendelton", email="billing@hospital.org", role="Accountant")
    ]
    db.add_all(users_data)
    db.commit()

    # 2. Departments
    departments_data = [
        Department(name="Cardiology", code="CARD", description="Heart & Cardiovascular Diseases"),
        Department(name="Neurology", code="NEUR", description="Brain & Nervous System Care"),
        Department(name="Orthopedics", code="ORTH", description="Bones, Joints & Musculoskeletal System"),
        Department(name="Pediatrics", code="PEDI", description="Child & Adolescent Healthcare"),
        Department(name="Oncology", code="ONCO", description="Cancer Care & Chemotherapy"),
        Department(name="General Medicine", code="GMED", description="Primary Care & Internal Medicine")
    ]
    db.add_all(departments_data)
    db.commit()

    # 3. Doctors
    docs_data = [
        Doctor(user_id=2, department_id=1, qualification="MD, DM (Cardiology)", experience_years=14, contact_number="+1-555-0101", email="m.thorne@hospital.org", consultation_fee=1200.0, rating=4.9),
        Doctor(user_id=3, department_id=2, qualification="MD, MCh (Neurology)", experience_years=11, contact_number="+1-555-0102", email="s.chen@hospital.org", consultation_fee=1500.0, rating=4.8),
        Doctor(user_id=4, department_id=3, qualification="MS (Orthopedics), FRCS", experience_years=16, contact_number="+1-555-0103", email="r.patel@hospital.org", consultation_fee=1000.0, rating=4.7),
        Doctor(user_id=None, department_id=4, qualification="MD (Pediatrics)", experience_years=8, contact_number="+1-555-0104", email="e.watson@hospital.org", consultation_fee=800.0, rating=4.6),
        Doctor(user_id=None, department_id=5, qualification="MD, DM (Oncology)", experience_years=18, contact_number="+1-555-0105", email="a.ross@hospital.org", consultation_fee=2000.0, rating=4.9),
        Doctor(user_id=None, department_id=6, qualification="MBBS, MD (Medicine)", experience_years=9, contact_number="+1-555-0106", email="h.green@hospital.org", consultation_fee=600.0, rating=4.5)
    ]
    db.add_all(docs_data)
    db.commit()

    # 4. Rooms & Beds
    wards = ["North Wing", "South Wing", "ICU Block", "Private Suite Wing"]
    bed_count = 0
    for r_num in range(101, 125):
        ward = random.choice(wards)
        r_type = "ICU" if ward == "ICU Block" else random.choice(["General", "Private", "Semi-Private"])
        price = 5000.0 if r_type == "ICU" else (3000.0 if r_type == "Private" else 1500.0)
        room = Room(room_number=f"R-{r_num}", room_type=r_type, ward_name=ward, floor=(r_num // 100), price_per_day=price)
        db.add(room)
        db.commit()

        # Add 2 beds per room
        for b in range(1, 3):
            bed_count += 1
            status = random.choice(["Available", "Occupied", "Available", "Cleaning"])
            bed = Bed(bed_number=f"B-{r_num}-{b}", room_id=room.id, status=status, is_icu=(r_type == "ICU"))
            db.add(bed)
    db.commit()

    # 5. Patients
    first_names = ["James", "Emma", "Liam", "Olivia", "Noah", "Ava", "William", "Sophia", "Lucas", "Isabella", "Ethan", "Mia", "Alexander", "Harper", "Benjamin", "Evelyn", "Daniel", "Abigail", "Henry", "Emily"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"]
    cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia", "San Antonio", "San Diego", "Dallas", "San Jose"]
    states = ["NY", "CA", "IL", "TX", "AZ", "PA", "TX", "CA", "TX", "CA"]
    insurance_provs = ["BlueCross", "Aetna", "UnitedHealth", "Cigna", "Kaiser", "Medicare", "None"]
    blood_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

    patients = []
    today = datetime.date.today()
    for i in range(1, 151):
        fn = random.choice(first_names)
        ln = random.choice(last_names)
        age = random.randint(18, 85)
        dob = today - datetime.timedelta(days=age*365 + random.randint(0, 300))
        c_idx = random.randint(0, len(cities)-1)
        p_status = random.choice(["Registered", "Admitted", "Discharged", "Outpatient"])

        patient = Patient(
            patient_code=f"PAT-{10000 + i}",
            first_name=fn,
            last_name=ln,
            age=age,
            gender=random.choice(["Male", "Female"]),
            date_of_birth=dob,
            blood_group=random.choice(blood_groups),
            phone=f"+1-555-{random.randint(1000, 9999)}",
            email=f"{fn.lower()}.{ln.lower()}{i}@example.com",
            address=f"{random.randint(100, 999)} Healthcare Blvd",
            city=cities[c_idx],
            state=states[c_idx],
            pin_code=f"{random.randint(10000, 99999)}",
            emergency_contact=f"+1-555-{random.randint(1000, 9999)}",
            insurance_provider=random.choice(insurance_provs),
            insurance_number=f"POL-{random.randint(100000, 999999)}",
            medical_history=random.choice(["Hypertension, Type 2 Diabetes", "Asthma", "High Cholesterol", "None", "Previous Appendectomy"]),
            allergies=random.choice(["Penicillin", "Dust Mites", "Peanuts", "None", "Sulfa Drugs"]),
            current_medications=random.choice(["Metformin 500mg", "Lisinopril 10mg", "Atorvastatin 20mg", "None", "Aspirin 81mg"]),
            status=p_status
        )
        patients.append(patient)
    db.add_all(patients)
    db.commit()

    # 6. Appointments
    appointments = []
    visit_types = ["Consultation", "Follow-up", "Routine Checkup"]
    statuses = ["Completed", "Scheduled", "Cancelled"]
    for i in range(1, 200):
        pat = random.choice(patients)
        doc = random.choice(docs_data)
        days_offset = random.randint(-60, 30)
        app_date = today + datetime.timedelta(days=days_offset)
        slot = random.choice(["09:00 AM - 09:30 AM", "10:30 AM - 11:00 AM", "02:00 PM - 02:30 PM", "04:00 PM - 04:30 PM"])
        
        status = "Scheduled" if days_offset > 0 else random.choice(["Completed", "Completed", "Cancelled"])
        app = Appointment(
            patient_id=pat.id,
            doctor_id=doc.id,
            appointment_date=app_date,
            time_slot=slot,
            token_number=random.randint(1, 40),
            visit_type=random.choice(visit_types),
            status=status,
            reason=random.choice(["Routine checkup", "Chest discomfort", "Persistent headache", "Joint pain assessment", "Pediatric vaccination"])
        )
        appointments.append(app)
    db.add_all(appointments)
    db.commit()

    # 7. Medicines
    med_list = [
        ("Amoxicillin 500mg", "Antibiotics", 5.0, 12.0, 300, "PharmaCorp"),
        ("Paracetamol 650mg", "Analgesics", 1.5, 4.0, 500, "HealthMed"),
        ("Atorvastatin 20mg", "Cardiovascular", 8.0, 18.0, 150, "BioGen"),
        ("Metformin 500mg", "Antidiabetic", 4.0, 10.0, 10, "PharmaCorp"), # Low stock trigger
        ("Ibuprofen 400mg", "Analgesics", 2.0, 5.5, 400, "MediSupply"),
        ("Omeprazole 20mg", "Gastrointestinal", 6.0, 14.0, 200, "BioGen"),
        ("Azithromycin 250mg", "Antibiotics", 12.0, 25.0, 8, "HealthMed") # Low stock trigger
    ]
    medicines = []
    for idx, (mname, cat, cp, sp, qty, sup) in enumerate(med_list):
        exp = today + datetime.timedelta(days=random.randint(30, 400))
        med = Medicine(
            name=mname,
            barcode=f"BAR-9900{idx+1}",
            category=cat,
            unit_price_purchase=cp,
            unit_price_selling=sp,
            stock_quantity=qty,
            reorder_level=20,
            expiry_date=exp,
            supplier_name=sup
        )
        medicines.append(med)
    db.add_all(medicines)
    db.commit()

    # 8. Admissions, Bills & Payments
    all_beds = db.query(Bed).all()
    for i in range(1, 60):
        pat = random.choice(patients)
        doc = random.choice(docs_data)
        bed = random.choice(all_beds)
        adm_days_ago = random.randint(5, 90)
        adm_date = datetime.datetime.now() - datetime.timedelta(days=adm_days_ago)
        stay_len = random.randint(2, 14)
        is_discharged = adm_days_ago > stay_len
        dis_date = adm_date + datetime.timedelta(days=stay_len) if is_discharged else None

        adm = Admission(
            patient_id=pat.id,
            doctor_id=doc.id,
            bed_id=bed.id,
            admission_date=adm_date,
            actual_discharge_date=dis_date,
            admission_type=random.choice(["Normal", "Emergency", "Operation"]),
            status="Discharged" if is_discharged else "Admitted",
            reason=random.choice(["Acute Coronary Syndrome", "Pneumonia", "Femur Fracture Surgery", "Stroke Management"]),
            readmitted=random.choice([False, False, False, True])
        )
        db.add(adm)
        db.commit()

        # Bill for admission
        c_fee = doc.consultation_fee
        r_fee = stay_len * 2000.0
        m_fee = random.uniform(800, 4000)
        l_fee = random.uniform(1000, 6000)
        op_fee = random.choice([0, 0, 15000.0, 25000.0])
        tot = c_fee + r_fee + m_fee + l_fee + op_fee
        disc = random.choice([0, 500.0, 1000.0])
        cov = tot * 0.7 if pat.insurance_provider != "None" else 0.0
        net = max(tot - disc - cov, 0.0)

        bill = Bill(
            patient_id=pat.id,
            admission_id=adm.id,
            bill_date=dis_date or adm_date,
            consultation_fee=c_fee,
            medicine_charges=m_fee,
            lab_charges=l_fee,
            room_charges=r_fee,
            operation_charges=op_fee,
            discount_amount=disc,
            insurance_coverage=cov,
            gst_rate=18.0,
            total_amount=tot,
            net_payable=net,
            payment_status="Paid" if is_discharged else random.choice(["Pending", "Partially Paid"])
        )
        db.add(bill)
        db.commit()

        if bill.payment_status == "Paid":
            pay = Payment(
                bill_id=bill.id,
                payment_date=bill.bill_date,
                amount_paid=net,
                payment_mode=random.choice(["Credit Card", "Insurance", "UPI", "Cash"]),
                transaction_id=f"TXN-{random.randint(100000, 999999)}"
            )
            db.add(pay)

    # 9. Audit Logs & Notifications
    audit_logs = [
        AuditLog(user_id=1, action="User Login", target_entity="User", details="Admin logged in successfully"),
        AuditLog(user_id=2, action="Patient Record Created", target_entity="Patient", details="Dr. Marcus created record PAT-10001"),
        AuditLog(user_id=5, action="Appointment Booked", target_entity="Appointment", details="Receptionist booked appointment #45")
    ]
    notifications = [
        Notification(title="Low Medicine Stock Alert", message="Metformin 500mg is below reorder level (10 units remaining).", category="LowStock"),
        Notification(title="Emergency Patient Arrival", message="ICU Bed #B-105-1 requested for urgent admission.", category="Alert")
    ]
    db.add_all(audit_logs)
    db.add_all(notifications)
    db.commit()
    db.close()

    print("Database seeding completed successfully!")

if __name__ == "__main__":
    seed_database()
