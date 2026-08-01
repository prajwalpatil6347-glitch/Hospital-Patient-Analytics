import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, scoped_session
import pandas as pd
import config
from database.models import Base

# Engine & Session setup
engine = create_engine(
    config.SQLALCHEMY_DATABASE_URI,
    connect_args={"check_same_thread": False} if "sqlite" in config.SQLALCHEMY_DATABASE_URI else {},
    pool_pre_ping=True
)

SessionLocal = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))

def init_db():
    """Create all tables in the database if they don't exist."""
    Base.metadata.create_all(bind=engine)

def get_db():
    """Context manager / dependency for DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def run_query(sql_query, params=None):
    """Execute raw SQL and return DataFrame for fast visualization."""
    with engine.connect() as conn:
        df = pd.read_sql_query(text(sql_query), conn, params=params)
    return df

# Analytical SQL Queries
def get_kpi_metrics():
    """Fetch core KPI numbers in a single optimized query set."""
    with engine.connect() as conn:
        total_patients = conn.execute(text("SELECT COUNT(*) FROM patients")).scalar() or 0
        admitted_patients = conn.execute(text("SELECT COUNT(*) FROM admissions WHERE status = 'Admitted'")).scalar() or 0
        discharged_patients = conn.execute(text("SELECT COUNT(*) FROM admissions WHERE status = 'Discharged'")).scalar() or 0
        total_appointments = conn.execute(text("SELECT COUNT(*) FROM appointments")).scalar() or 0
        total_doctors = conn.execute(text("SELECT COUNT(*) FROM doctors")).scalar() or 0
        total_departments = conn.execute(text("SELECT COUNT(*) FROM departments")).scalar() or 0
        total_revenue = conn.execute(text("SELECT COALESCE(SUM(total_amount), 0) FROM bills WHERE payment_status = 'Paid'")).scalar() or 0
        
        # Bed metrics
        total_beds = conn.execute(text("SELECT COUNT(*) FROM beds")).scalar() or 1
        occupied_beds = conn.execute(text("SELECT COUNT(*) FROM beds WHERE status = 'Occupied'")).scalar() or 0
        available_beds = total_beds - occupied_beds
        
        # ICU metrics
        total_icu = conn.execute(text("SELECT COUNT(*) FROM beds WHERE is_icu = 1")).scalar() or 1
        occupied_icu = conn.execute(text("SELECT COUNT(*) FROM beds WHERE is_icu = 1 AND status = 'Occupied'")).scalar() or 0
        icu_occupancy_pct = round((occupied_icu / total_icu) * 100, 1) if total_icu > 0 else 0
        
        # Readmission rate
        total_readmissions = conn.execute(text("SELECT COUNT(*) FROM admissions WHERE readmitted = 1")).scalar() or 0
        readmission_rate = round((total_readmissions / max(admitted_patients + discharged_patients, 1)) * 100, 1)

    return {
        "total_patients": total_patients,
        "admitted_patients": admitted_patients,
        "discharged_patients": discharged_patients,
        "total_appointments": total_appointments,
        "total_doctors": total_doctors,
        "total_departments": total_departments,
        "total_revenue": total_revenue,
        "available_beds": available_beds,
        "icu_occupancy_pct": icu_occupancy_pct,
        "readmission_rate": readmission_rate
    }
