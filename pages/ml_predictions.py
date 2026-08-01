import streamlit as st
import pandas as pd
import plotly.express as px
from ml.predict import predict_readmission, predict_length_of_stay, predict_disease_risk, get_model_metrics
from utils.charts import create_bar_chart

def render_ml_predictions():
    st.markdown("## 🤖 Clinical Machine Learning Predictive Suite")
    st.caption("AI-driven predictions for Patient Readmission, Length of Stay, and Chronic Disease Risk")

    tab1, tab2 = st.tabs(["🔮 Real-Time Clinical Inference Tool", "📊 Model Evaluation & Metrics Dashboard"])

    # --- TAB 1: REAL-TIME INFERENCE ---
    with tab1:
        st.markdown("### 📋 Input Patient Clinical Parameters")
        with st.form("ml_inference_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                age = st.slider("Patient Age", 18, 95, 54)
                gender = st.selectbox("Gender", ["Female", "Male"])
                gender_val = 1 if gender == "Male" else 0
                sys_bp = st.number_input("Systolic Blood Pressure (mmHg)", 80, 200, 135)
            with c2:
                dia_bp = st.number_input("Diastolic Blood Pressure (mmHg)", 50, 130, 85)
                glucose = st.number_input("Fasting Glucose Level (mg/dL)", 60, 300, 140)
                bmi = st.number_input("Body Mass Index (BMI)", 15.0, 45.0, 28.5)
            with c3:
                num_prev_admissions = st.number_input("Prior Admissions (Past 12 Months)", 0, 10, 2)
                chronic_conditions = st.number_input("Count of Chronic Conditions", 0, 6, 1)

            submit_pred = st.form_submit_button("Run Predictive Analysis Models", use_container_width=True)

        if submit_pred:
            features = {
                "age": age,
                "gender": gender_val,
                "sys_bp": sys_bp,
                "dia_bp": dia_bp,
                "glucose": glucose,
                "bmi": bmi,
                "num_prev_admissions": num_prev_admissions,
                "chronic_conditions": chronic_conditions
            }

            readmit_res = predict_readmission(features)
            los_res = predict_length_of_stay(features)
            risk_res = predict_disease_risk(features)

            st.markdown("---")
            st.markdown("### 🎯 Model Prediction Results")

            col_r1, col_r2, col_r3 = st.columns(3)
            with col_r1:
                st.markdown(f"""
                    <div class="metric-card" style="border-left-color: #f43f5e;">
                        <div class="metric-title">30-Day Readmission Risk</div>
                        <div class="metric-value">{readmit_res.get('probability', 0)*100:.1f}%</div>
                        <div class="metric-subtitle">Risk Level: <b>{readmit_res.get('risk_level', 'N/A')}</b></div>
                    </div>
                """, unsafe_allow_html=True)
            with col_r2:
                st.markdown(f"""
                    <div class="metric-card" style="border-left-color: #38bdf8;">
                        <div class="metric-title">Expected Length of Stay</div>
                        <div class="metric-value">{los_res.get('expected_stay_days', 'N/A')} Days</div>
                        <div class="metric-subtitle">Estimated In-Patient Stay</div>
                    </div>
                """, unsafe_allow_html=True)
            with col_r3:
                st.markdown(f"""
                    <div class="metric-card" style="border-left-color: #a855f7;">
                        <div class="metric-title">Chronic Disease Risk</div>
                        <div class="metric-value">{risk_res.get('probability', 0)*100:.1f}%</div>
                        <div class="metric-subtitle">Category: <b>{risk_res.get('risk_level', 'N/A')}</b></div>
                    </div>
                """, unsafe_allow_html=True)

    # --- TAB 2: MODEL EVALUATION & METRICS ---
    with tab2:
        st.markdown("### 🏆 Scikit-Learn Model Performance Metrics")
        metrics = get_model_metrics()

        if metrics:
            r_metrics = metrics.get("readmission", {})
            st.markdown(f"""
                - **Accuracy:** `{r_metrics.get('accuracy', 0)*100:.2f}%`
                - **Precision:** `{r_metrics.get('precision', 0)*100:.2f}%`
                - **Recall:** `{r_metrics.get('recall', 0)*100:.2f}%`
                - **F1 Score:** `{r_metrics.get('f1', 0)*100:.2f}%`
                - **ROC AUC:** `{r_metrics.get('roc_auc', 0):.3f}`
            """)

            st.markdown("#### 🌟 Readmission Feature Importances")
            fi_dict = r_metrics.get("feature_importances", {})
            fi_df = pd.DataFrame(list(fi_dict.items()), columns=["Feature", "Importance"]).sort_values(by="Importance", ascending=False)
            
            fig_fi = create_bar_chart(fi_df, x_col="Feature", y_col="Importance", title="Feature Importance Plot")
            st.plotly_chart(fig_fi, use_container_width=True)
        else:
            st.warning("No trained model metrics found.")
