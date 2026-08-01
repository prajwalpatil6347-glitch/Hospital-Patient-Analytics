import re
import pandas as pd
import numpy as np

def validate_email(email: str) -> bool:
    """Validate email format using regex."""
    if not email:
        return True # Optional field
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return bool(re.match(pattern, email))

def validate_phone(phone: str) -> bool:
    """Validate phone number format."""
    pattern = r"^\+?[0-9\s\-]{7,15}$"
    return bool(re.match(pattern, phone))

def clean_patient_data(df: pd.DataFrame) -> pd.DataFrame:
    """Handle missing values, duplicate removal, invalid records for patient dataset."""
    df_clean = df.copy()

    # Drop duplicate records based on patient code or phone
    if "patient_code" in df_clean.columns:
        df_clean = df_clean.drop_duplicates(subset=["patient_code"])

    # Fill missing text columns
    if "insurance_provider" in df_clean.columns:
        df_clean["insurance_provider"] = df_clean["insurance_provider"].fillna("None")

    # Remove impossible age outliers (< 0 or > 120)
    if "age" in df_clean.columns:
        df_clean = df_clean[(df_clean["age"] >= 0) & (df_clean["age"] <= 120)]

    return df_clean

def detect_outliers_iqr(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Detect statistical outliers in a numeric column using IQR method."""
    if column not in df.columns or df[column].dropna().empty:
        return pd.DataFrame()

    q1 = df[column].quantile(0.25)
    q3 = df[column].quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - (1.5 * iqr)
    upper_bound = q3 + (1.5 * iqr)

    outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)]
    return outliers
