import os
import sys
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, mean_squared_error, r2_score

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import config

def generate_synthetic_dataset(n_samples=1200):
    """Generate realistic clinical data for ML training."""
    np.random.seed(42)

    age = np.random.randint(18, 90, size=n_samples)
    gender = np.random.choice([0, 1], size=n_samples) # 0: Female, 1: Male
    sys_bp = np.random.randint(90, 180, size=n_samples)
    dia_bp = np.random.randint(60, 110, size=n_samples)
    glucose = np.random.randint(70, 250, size=n_samples)
    bmi = np.random.uniform(18.5, 42.0, size=n_samples)
    num_prev_admissions = np.random.poisson(lam=0.8, size=n_samples)
    chronic_conditions = np.random.randint(0, 4, size=n_samples) # count of chronic diseases

    # Target 1: Readmission Risk (1: Yes, 0: No)
    readmission_score = (age * 0.03) + (sys_bp * 0.02) + (num_prev_admissions * 0.8) + (chronic_conditions * 0.5) + np.random.normal(0, 1, size=n_samples)
    readmitted = (readmission_score > 4.2).astype(int)

    # Target 2: Length of Stay (days)
    length_of_stay = np.round(2 + (age * 0.08) + (chronic_conditions * 1.5) + (sys_bp * 0.03) + np.random.normal(0, 1.5, size=n_samples))
    length_of_stay = np.clip(length_of_stay, 1, 30)

    # Target 3: High Disease Risk (1: High, 0: Normal)
    disease_risk_score = (glucose * 0.02) + (bmi * 0.08) + (sys_bp * 0.03) + np.random.normal(0, 1, size=n_samples)
    disease_risk = (disease_risk_score > 8.5).astype(int)

    df = pd.DataFrame({
        "age": age,
        "gender": gender,
        "sys_bp": sys_bp,
        "dia_bp": dia_bp,
        "glucose": glucose,
        "bmi": bmi,
        "num_prev_admissions": num_prev_admissions,
        "chronic_conditions": chronic_conditions,
        "readmitted": readmitted,
        "length_of_stay": length_of_stay,
        "disease_risk": disease_risk
    })
    return df

def train_and_save_models():
    print("Generating training dataset...")
    df = generate_synthetic_dataset()

    X = df[["age", "gender", "sys_bp", "dia_bp", "glucose", "bmi", "num_prev_admissions", "chronic_conditions"]]
    y_readmit = df["readmitted"]
    y_los = df["length_of_stay"]
    y_risk = df["disease_risk"]

    models_dir = config.ML_MODELS_DIR
    os.makedirs(models_dir, exist_ok=True)

    metrics_summary = {}

    # 1. Readmission Classifier
    X_train, X_test, y_train, y_test = train_test_split(X, y_readmit, test_size=0.2, random_state=42)
    clf_readmit = RandomForestClassifier(n_estimators=100, random_state=42)
    clf_readmit.fit(X_train, y_train)

    y_pred = clf_readmit.predict(X_test)
    y_prob = clf_readmit.predict_proba(X_test)[:, 1]

    metrics_summary["readmission"] = {
        "accuracy": accuracy_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred),
        "recall": recall_score(y_test, y_pred),
        "f1": f1_score(y_test, y_pred),
        "roc_auc": roc_auc_score(y_test, y_prob),
        "cm": confusion_matrix(y_test, y_pred).tolist(),
        "feature_importances": dict(zip(X.columns, clf_readmit.feature_importances_))
    }
    joblib.dump(clf_readmit, os.path.join(models_dir, "readmission_model.joblib"))

    # 2. Length of Stay Regressor
    X_train, X_test, y_train, y_test = train_test_split(X, y_los, test_size=0.2, random_state=42)
    reg_los = RandomForestRegressor(n_estimators=100, random_state=42)
    reg_los.fit(X_train, y_train)

    y_pred_los = reg_los.predict(X_test)
    metrics_summary["length_of_stay"] = {
        "rmse": np.sqrt(mean_squared_error(y_test, y_pred_los)),
        "r2": r2_score(y_test, y_pred_los),
        "feature_importances": dict(zip(X.columns, reg_los.feature_importances_))
    }
    joblib.dump(reg_los, os.path.join(models_dir, "los_model.joblib"))

    # 3. Disease Risk Classifier
    X_train, X_test, y_train, y_test = train_test_split(X, y_risk, test_size=0.2, random_state=42)
    clf_risk = GradientBoostingClassifier(n_estimators=100, random_state=42)
    clf_risk.fit(X_train, y_train)

    y_pred_risk = clf_risk.predict(X_test)
    y_prob_risk = clf_risk.predict_proba(X_test)[:, 1]

    metrics_summary["disease_risk"] = {
        "accuracy": accuracy_score(y_test, y_pred_risk),
        "precision": precision_score(y_test, y_pred_risk),
        "recall": recall_score(y_test, y_pred_risk),
        "f1": f1_score(y_test, y_pred_risk),
        "roc_auc": roc_auc_score(y_test, y_prob_risk),
        "cm": confusion_matrix(y_test, y_pred_risk).tolist(),
        "feature_importances": dict(zip(X.columns, clf_risk.feature_importances_))
    }
    joblib.dump(clf_risk, os.path.join(models_dir, "disease_risk_model.joblib"))

    # Save metrics JSON
    joblib.dump(metrics_summary, os.path.join(models_dir, "model_metrics.joblib"))
    print("Machine learning models trained and serialized successfully!")

if __name__ == "__main__":
    train_and_save_models()
