import streamlit as st
import pandas as pd
from database.database import get_kpi_metrics, run_query
from utils.charts import create_line_chart, create_bar_chart, create_pie_chart, create_gauge_chart

def render_dashboard():
    st.markdown("## 📊 Executive Hospital Dashboard")
    st.caption("Real-time operational indicators, occupancy metrics, and financial performance")

    metrics = get_kpi_metrics()

    # 1. Primary Top KPI Cards Grid
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #38bdf8;">
                <div class="metric-title">Total Patients</div>
                <div class="metric-value">{metrics['total_patients']:,}</div>
                <div class="metric-subtitle">Registered Patients</div>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #f43f5e;">
                <div class="metric-title">Admitted Patients</div>
                <div class="metric-value">{metrics['admitted_patients']}</div>
                <div class="metric-subtitle">Active In-patients</div>
            </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #10b981;">
                <div class="metric-title">Total Revenue</div>
                <div class="metric-value">${metrics['total_revenue']:,.0f}</div>
                <div class="metric-subtitle">Completed Payments</div>
            </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #f59e0b;">
                <div class="metric-title">Available Beds</div>
                <div class="metric-value">{metrics['available_beds']}</div>
                <div class="metric-subtitle">Ready for Admission</div>
            </div>
        """, unsafe_allow_html=True)
    with col5:
        st.markdown(f"""
            <div class="metric-card" style="border-left-color: #a855f7;">
                <div class="metric-title">ICU Occupancy</div>
                <div class="metric-value">{metrics['icu_occupancy_pct']}%</div>
                <div class="metric-subtitle">Capacity Utilization</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 2. Charts Row 1: Daily Revenue & Department Distribution
    c1, c2 = st.columns([2, 1])
    with c1:
        rev_df = run_query("""
            SELECT DATE(bill_date) as date, SUM(total_amount) as revenue
            FROM bills
            GROUP BY DATE(bill_date)
            ORDER BY DATE(bill_date) ASC
            LIMIT 30
        """)
        if not rev_df.empty:
            fig_rev = create_line_chart(rev_df, x_col="date", y_col="revenue", title="📈 30-Day Hospital Revenue Trend ($)")
            st.plotly_chart(fig_rev, use_container_width=True)
        else:
            st.info("No revenue data available.")

    with c2:
        dept_df = run_query("""
            SELECT d.name as department, COUNT(a.id) as appointments
            FROM departments d
            JOIN doctors doc ON doc.department_id = d.id
            JOIN appointments a ON a.doctor_id = doc.id
            GROUP BY d.name
        """)
        if not dept_df.empty:
            fig_pie = create_pie_chart(dept_df, names_col="department", values_col="appointments", title="🩺 Appointments by Department")
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No department data available.")

    # 3. Charts Row 2: Gauge Occupancy & Bed Matrix Summary
    g1, g2 = st.columns([1, 2])
    with g1:
        total_beds_cnt = metrics['available_beds'] + metrics['admitted_patients']
        occ_pct = round((metrics['admitted_patients'] / max(total_beds_cnt, 1)) * 100, 1)
        fig_gauge = create_gauge_chart(occ_pct, title="Overall Bed Occupancy Rate (%)")
        st.plotly_chart(fig_gauge, use_container_width=True)

    with g2:
        st.markdown("### 🛏️ Live Ward Bed Status Matrix")
        beds_df = run_query("""
            SELECT r.ward_name, b.status, COUNT(b.id) as count
            FROM beds b
            JOIN rooms r ON r.id = b.room_id
            GROUP BY r.ward_name, b.status
        """)
        if not beds_df.empty:
            pivot_beds = beds_df.pivot(index="ward_name", columns="status", values="count").fillna(0)
            st.dataframe(pivot_beds, use_container_width=True)
        else:
            st.info("No bed status records found.")
