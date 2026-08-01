import os
import sys
import joblib
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import config

def load_model(model_name):
    """Load serialized joblib model."""
    path = os.path.join(config.ML_MODELS_DIR, f"{model_name}.joblib")
    if os.path.exists(path):
        return joblib.load(path)
    return None

def predict_readmission(patient_features: dict):
    """Predict readmission risk probability & binary classification."""
    model = load_model("readmission_model")
    if not model:
        return {"error": "Model not trained"}

    df = pd.DataFrame([patient_features])
    prob = model.predict_proba(df)[0][1]
    pred = int(model.predict(df)[0])
    risk_level = "High" if prob > 0.65 else ("Medium" if prob > 0.35 else "Low")

    return {
        "readmission_predicted": pred,
        "probability": float(prob),
        "risk_level": risk_level
    }

def predict_length_of_stay(patient_features: dict):
    """Predict expected length of hospital stay in days."""
    model = load_model("los_model")
    if not model:
        return {"error": "Model not trained"}

    df = pd.DataFrame([patient_features])
    pred_days = float(model.predict(df)[0])
    return {
        "expected_stay_days": round(pred_days, 1)
    }

def predict_disease_risk(patient_features: dict):
    """Predict overall chronic disease risk."""
    model = load_model("disease_risk_model")
    if not model:
        return {"error": "Model not trained"}

    df = pd.DataFrame([patient_features])
    prob = model.predict_proba(df)[0][1]
    pred = int(model.predict(df)[0])
    risk_level = "High Risk" if prob > 0.5 else "Low / Normal Risk"

    return {
        "disease_risk_predicted": pred,
        "probability": float(prob),
        "risk_level": risk_level
    }

def get_model_metrics():
    """Retrieve saved evaluation metrics."""
    return load_model("model_metrics")
