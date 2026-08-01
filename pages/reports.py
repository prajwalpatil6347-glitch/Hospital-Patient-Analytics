import streamlit as st
import pandas as pd
from database.database import run_query, get_kpi_metrics
from utils.export import generate_pdf_report, export_to_excel, export_to_csv

def render_reports():
    st.markdown("## 📄 Automated Report Builder & Export Center")
    st.caption("Generate executive medical summaries and export data in PDF, Excel, and CSV formats")

    report_type = st.selectbox("Select Report Type", [
        "Patient Master Directory Report",
        "Financial Revenue & Billing Report",
        "Doctor Performance Report",
        "Hospital Capacity & Occupancy Report"
    ])

    if report_type == "Patient Master Directory Report":
        df = run_query("SELECT patient_code, first_name, last_name, age, gender, blood_group, phone, city, status FROM patients LIMIT 100")
        title = "Patient Master Directory"
    elif report_type == "Financial Revenue & Billing Report":
        df = run_query("SELECT id as bill_id, bill_date, total_amount, discount_amount, net_payable, payment_status FROM bills ORDER BY id DESC LIMIT 100")
        title = "Financial Revenue Summary"
    elif report_type == "Doctor Performance Report":
        df = run_query("SELECT doc.id, d.name as department, doc.rating, doc.consultation_fee, doc.experience_years FROM doctors doc JOIN departments d ON d.id = doc.department_id")
        title = "Doctor Performance Summary"
    else:
        df = run_query("SELECT r.ward_name, r.room_number, b.bed_number, b.status, b.is_icu FROM beds b JOIN rooms r ON r.id = b.room_id")
        title = "Hospital Bed Capacity Report"

    st.dataframe(df, use_container_width=True)

    st.markdown("### 📥 Download Formats")
    c1, c2, c3 = st.columns(3)
    with c1:
        metrics = get_kpi_metrics()
        pdf_bytes = generate_pdf_report(title, df, metrics)
        st.download_button(
            "📄 Download Executive PDF Report",
            data=pdf_bytes,
            file_name=f"{title.replace(' ', '_')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )
    with c2:
        excel_bytes = export_to_excel({title[:31]: df})
        st.download_button(
            "📊 Download Excel Workbook (.xlsx)",
            data=excel_bytes,
            file_name=f"{title.replace(' ', '_')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    with c3:
        st.download_button(
            "📝 Download CSV File (.csv)",
            data=export_to_csv(df),
            file_name=f"{title.replace(' ', '_')}.csv",
            mime="text/csv",
            use_container_width=True
        )
