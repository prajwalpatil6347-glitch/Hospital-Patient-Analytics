import streamlit as st
import pandas as pd
from database.database import run_query
from utils.charts import (
    create_line_chart, create_bar_chart, create_pie_chart, create_heatmap,
    create_scatter_plot, create_treemap, create_sunburst, create_histogram,
    create_box_plot, create_area_chart, create_gauge_chart, create_funnel_chart
)

def render_analytics():
    st.markdown("## 📈 Advanced Business Intelligence & Analytics")
    st.caption("Deep-dive interactive data visualization across Clinical, Financial, and Operational domains")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🦠 Disease Analytics", 
        "💰 Revenue Analytics", 
        "👨‍👩‍👧‍👦 Patient Analytics", 
        "👨‍⚕️ Doctor Analytics", 
        "🏥 Operations Analytics"
    ])

    # --- TAB 1: DISEASE ANALYTICS ---
    with tab1:
        st.markdown("### 🦠 Clinical Disease & Diagnostic Trends")
        c1, c2 = st.columns(2)
        with c1:
            disease_data = pd.DataFrame({
                "category": ["Cardiovascular", "Cardiovascular", "Neurology", "Neurology", "Orthopedics", "Pediatrics"],
                "disease": ["Hypertension", "Coronary Artery Disease", "Migraine", "Stroke", "Osteoarthritis", "Asthma"],
                "case_count": [45, 28, 19, 14, 32, 22]
            })
            fig_tree = create_treemap(disease_data, path_cols=["category", "disease"], values_col="case_count", title="Disease Frequency Treemap")
            st.plotly_chart(fig_tree, use_container_width=True)

        with c2:
            fig_sun = create_sunburst(disease_data, path_cols=["category", "disease"], values_col="case_count", title="Department Disease Breakdown")
            st.plotly_chart(fig_sun, use_container_width=True)

    # --- TAB 2: REVENUE ANALYTICS ---
    with tab2:
        st.markdown("### 💰 Financial & Revenue Performance")
        c1, c2 = st.columns(2)
        with c1:
            rev_df = run_query("""
                SELECT DATE(bill_date) as date, SUM(total_amount) as daily_revenue
                FROM bills
                GROUP BY DATE(bill_date)
                ORDER BY DATE(bill_date) ASC
            """)
            if not rev_df.empty:
                rev_df['cumulative_revenue'] = rev_df['daily_revenue'].cumsum()
                fig_area = create_area_chart(rev_df, x_col="date", y_col="cumulative_revenue", title="Cumulative Revenue Growth ($)")
                st.plotly_chart(fig_area, use_container_width=True)

        with c2:
            pay_df = run_query("""
                SELECT payment_mode, SUM(amount_paid) as total_paid
                FROM payments
                GROUP BY payment_mode
            """)
            if not pay_df.empty:
                fig_pie = create_pie_chart(pay_df, names_col="payment_mode", values_col="total_paid", title="Revenue Split by Payment Mode")
                st.plotly_chart(fig_pie, use_container_width=True)

    # --- TAB 3: PATIENT ANALYTICS ---
    with tab3:
        st.markdown("### 👨‍👩‍👧‍👦 Demographics & Patient Insights")
        c1, c2 = st.columns(2)
        with c1:
            pat_df = run_query("SELECT age, blood_group, city, state FROM patients")
            if not pat_df.empty:
                fig_hist = create_histogram(pat_df, x_col="age", title="Patient Age Demographics Distribution")
                st.plotly_chart(fig_hist, use_container_width=True)

        with c2:
            if not pat_df.empty:
                bg_counts = pat_df['blood_group'].value_counts().reset_index()
                bg_counts.columns = ['blood_group', 'count']
                fig_donut = create_pie_chart(bg_counts, names_col="blood_group", values_col="count", title="Blood Group Distribution")
                st.plotly_chart(fig_donut, use_container_width=True)

    # --- TAB 4: DOCTOR ANALYTICS ---
    with tab4:
        st.markdown("### 👨‍⚕️ Medical Specialist Analytics")
        doc_df = run_query("""
            SELECT doc.id, d.name as department, COUNT(a.id) as appointments_count
            FROM doctors doc
            JOIN departments d ON d.id = doc.department_id
            LEFT JOIN appointments a ON a.doctor_id = doc.id
            GROUP BY doc.id
        """)
        if not doc_df.empty:
            fig_bar = create_bar_chart(doc_df, x_col="department", y_col="appointments_count", title="Total Consultations per Department")
            st.plotly_chart(fig_bar, use_container_width=True)

    # --- TAB 5: OPERATIONS ANALYTICS ---
    with tab5:
        st.markdown("### 🏥 Hospital Operational Flow & Capacity")
        c1, c2 = st.columns(2)
        with c1:
            stages = ["Appointments Scheduled", "Consultations Completed", "Admitted In-Patients", "Discharged Successfully"]
            values = [200, 160, 60, 45]
            fig_funnel = create_funnel_chart(stages, values, title="Patient Care Journey Funnel")
            st.plotly_chart(fig_funnel, use_container_width=True)

        with c2:
            los_df = pd.DataFrame({
                "department": ["Cardiology", "Cardiology", "Neurology", "Neurology", "Orthopedics", "Orthopedics"],
                "length_of_stay": [4, 7, 5, 12, 3, 6]
            })
            fig_box = create_box_plot(los_df, x_col="department", y_col="length_of_stay", title="Length of Stay (Days) Variance by Department")
            st.plotly_chart(fig_box, use_container_width=True)
