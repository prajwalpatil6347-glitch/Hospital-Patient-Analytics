import os
import sys
import pytest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from utils.auth import hash_password, verify_password, authenticate_user
from database.database import get_kpi_metrics, run_query
from ml.predict import predict_readmission, predict_length_of_stay, predict_disease_risk
from utils.validation import validate_email, validate_phone, clean_patient_data
from utils.export import generate_pdf_invoice, export_to_csv
import pandas as pd

def test_password_hashing():
    pw = "secret123"
    hashed = hash_password(pw)
    assert hashed != pw
    assert verify_password(pw, hashed) is True
    assert verify_password("wrongpw", hashed) is False

def test_authentication():
    user = authenticate_user("admin", "admin123")
    assert user is not None
    assert user["role"] == "Admin"

    invalid_user = authenticate_user("admin", "wrongpassword")
    assert invalid_user is None

def test_database_kpi_metrics():
    metrics = get_kpi_metrics()
    assert isinstance(metrics, dict)
    assert "total_patients" in metrics
    assert metrics["total_patients"] > 0
    assert "total_revenue" in metrics

def test_ml_predictions():
    sample_features = {
        "age": 62,
        "gender": 1,
        "sys_bp": 145,
        "dia_bp": 92,
        "glucose": 160,
        "bmi": 31.2,
        "num_prev_admissions": 2,
        "chronic_conditions": 2
    }

    readmit_res = predict_readmission(sample_features)
    assert "probability" in readmit_res
    assert 0.0 <= readmit_res["probability"] <= 1.0
    assert "risk_level" in readmit_res

    los_res = predict_length_of_stay(sample_features)
    assert "expected_stay_days" in los_res
    assert los_res["expected_stay_days"] > 0

def test_validation_utils():
    assert validate_email("doctor@hospital.org") is True
    assert validate_email("invalid-email") is False
    assert validate_phone("+1-555-0101") is True

def test_pdf_invoice_generation():
    invoice_data = {
        "bill_id": 999,
        "bill_date": "2026-07-31",
        "patient_name": "Test Patient",
        "patient_code": "PAT-99999",
        "doctor_name": "Dr. Test Specialist",
        "insurance_provider": "BlueCross",
        "consultation_fee": 500.0,
        "room_charges": 1500.0,
        "medicine_charges": 300.0,
        "lab_charges": 200.0,
        "operation_charges": 0.0,
        "total_amount": 2500.0,
        "discount_amount": 100.0,
        "insurance_coverage": 1000.0,
        "net_payable": 1400.0
    }
    pdf_bytes = generate_pdf_invoice(invoice_data)
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 500
