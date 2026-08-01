import streamlit as st
import pandas as pd
import datetime
from database.database import run_query, SessionLocal
from database.models import Appointment, Patient, Doctor, AuditLog

def render_appointments():
    st.markdown("## 📅 Appointment Scheduling & Queue Management")
    st.caption("Book consultation slots, issue queue tokens, and manage appointment schedules")

    tab1, tab2 = st.tabs(["📌 Schedule Overview & Tokens", "➕ Book New Appointment"])

    with tab1:
        st.markdown("### 📋 Scheduled & Recent Appointments")
        c1, c2 = st.columns(2)
        with c1:
            sel_date = st.date_input("Filter Date", value=datetime.date.today())
        with c2:
            sel_status = st.selectbox("Status Filter", ["All", "Scheduled", "Completed", "Cancelled"])

        sql = """
            SELECT a.id as app_id, a.appointment_date, a.time_slot, a.token_number, 
                   a.visit_type, a.status, a.reason,
                   (p.first_name || ' ' || p.last_name) as patient_name, p.patient_code,
                   (d.qualification) as doctor_info
            FROM appointments a
            JOIN patients p ON p.id = a.patient_id
            JOIN doctors d ON d.id = a.doctor_id
            WHERE 1=1
        """
        params = {}
        if sel_date:
            sql += " AND a.appointment_date = :app_date"
            params['app_date'] = sel_date
        if sel_status != "All":
            sql += " AND a.status = :status"
            params['status'] = sel_status

        sql += " ORDER BY a.token_number ASC"
        apps_df = run_query(sql, params)

        if not apps_df.empty:
            st.dataframe(apps_df, use_container_width=True)
        else:
            st.info(f"No appointments found for date: {sel_date}")

    with tab2:
        st.markdown("### ✍️ Book Appointment Form")
        db = SessionLocal()
        patients = db.query(Patient).all()
        doctors = db.query(Doctor).all()
        db.close()

        p_dict = {f"{p.patient_code} - {p.first_name} {p.last_name}": p.id for p in patients}
        d_dict = {f"Doc #{d.id} ({d.qualification})": d.id for d in doctors}

        with st.form("book_appointment_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                sel_patient_str = st.selectbox("Select Patient*", list(p_dict.keys()) if p_dict else ["None"])
                app_date = st.date_input("Appointment Date*", value=datetime.date.today())
                slot = st.selectbox("Time Slot*", ["09:00 AM - 09:30 AM", "10:00 AM - 10:30 AM", "11:00 AM - 11:30 AM", "02:00 PM - 02:30 PM", "04:00 PM - 04:30 PM"])
            with col2:
                sel_doctor_str = st.selectbox("Select Doctor*", list(d_dict.keys()) if d_dict else ["None"])
                visit_type = st.selectbox("Visit Type*", ["Consultation", "Follow-up", "Routine Checkup"])
                reason = st.text_area("Chief Complaint / Reason", placeholder="Describe symptoms...")

            submit_book = st.form_submit_button("Book Appointment & Issue Token", use_container_width=True)

            if submit_book and p_dict and d_dict:
                p_id = p_dict[sel_patient_str]
                d_id = d_dict[sel_doctor_str]

                db = SessionLocal()
                try:
                    # Calculate next token number for doctor on that date
                    existing_tokens = db.query(Appointment).filter(
                        Appointment.doctor_id == d_id,
                        Appointment.appointment_date == app_date
                    ).count()
                    token_num = existing_tokens + 1

                    new_app = Appointment(
                        patient_id=p_id,
                        doctor_id=d_id,
                        appointment_date=app_date,
                        time_slot=slot,
                        token_number=token_num,
                        visit_type=visit_type,
                        status="Scheduled",
                        reason=reason
                    )
                    db.add(new_app)
                    db.commit()
                    st.success(f"Appointment booked successfully! Issued Token Number: **#{token_num}**")
                finally:
                    db.close()
