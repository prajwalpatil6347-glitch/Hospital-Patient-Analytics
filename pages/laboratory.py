import streamlit as st
import pandas as pd
from database.database import run_query

def render_laboratory():
    st.markdown("## 🔬 Laboratory & Diagnostics Module")
    st.caption("Order, process, and review diagnostic tests (Blood, X-Ray, MRI, CT Scan)")

    lab_df = run_query("""
        SELECT l.id as test_id, (p.first_name || ' ' || p.last_name) as patient_name,
               p.patient_code, l.test_name, l.test_category, l.test_date, 
               l.status, l.reviewed_by_doctor
        FROM laboratory_tests l
        JOIN patients p ON p.id = l.patient_id
        ORDER BY l.test_date DESC
    """)

    st.markdown("### 📋 Recent Lab Diagnostic Orders")
    if not lab_df.empty:
        st.dataframe(lab_df, use_container_width=True)
    else:
        st.info("No laboratory diagnostic tests found.")
