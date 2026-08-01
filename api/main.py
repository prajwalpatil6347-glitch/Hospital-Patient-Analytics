import os
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from database.database import get_kpi_metrics, run_query
from ml.predict import predict_readmission, predict_length_of_stay

app = FastAPI(
    title="Hospital Patient Analytics REST API",
    description="RESTful integration API for patient records, KPIs, and ML predictions",
    version="2.5.0"
)

class ReadmissionPredictionInput(BaseModel):
    age: int = 55
    gender: int = 1 # 0: Female, 1: Male
    sys_bp: int = 135
    dia_bp: int = 85
    glucose: int = 140
    bmi: float = 28.5
    num_prev_admissions: int = 2
    chronic_conditions: int = 1

@app.get("/")
def root():
    return {"message": "Hospital Patient Analytics REST API Services operational", "version": "2.5.0"}

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "database": "connected"}

@app.get("/api/analytics/kpis")
def get_kpis():
    metrics = get_kpi_metrics()
    return metrics

@app.get("/api/patients")
def get_patients(limit: int = 50):
    df = run_query("SELECT id, patient_code, first_name, last_name, age, gender, blood_group, phone, status FROM patients LIMIT :limit", {"limit": limit})
    return df.to_dict(orient="records")

@app.post("/api/predict/readmission")
def api_predict_readmission(input_data: ReadmissionPredictionInput):
    res = predict_readmission(input_data.dict())
    return res

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
