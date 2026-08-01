import streamlit as st
import pandas as pd
import datetime
from database.database import run_query, SessionLocal
from database.models import Admission, Bed, Room, Patient, Doctor

def render_admissions():
    st.markdown("## 🛏️ In-Patient Admissions & Ward Management")
    st.caption("Track ward capacity, manage bed assignments, and discharge patients")

    tab1, tab2 = st.tabs(["📋 Active In-Patients Roster", "➕ Process New Admission"])

    with tab1:
        st.markdown("### 🏥 Currently Admitted Patients")
        adm_df = run_query("""
            SELECT a.id as admission_id, (p.first_name || ' ' || p.last_name) as patient_name,
                   p.patient_code, r.ward_name, r.room_number, b.bed_number, 
                   a.admission_type, a.admission_date, a.expected_discharge_date, a.status
            FROM admissions a
            JOIN patients p ON p.id = a.patient_id
            JOIN beds b ON b.id = a.bed_id
            JOIN rooms r ON r.id = b.room_id
            WHERE a.status = 'Admitted'
            ORDER BY a.admission_date DESC
        """)

        if not adm_df.empty:
            st.dataframe(adm_df, use_container_width=True)
        else:
            st.info("No active in-patient admissions.")

        st.markdown("### 🛏️ Bed Grid Layout Tracker")
        bed_df = run_query("""
            SELECT b.id, b.bed_number, b.status, b.is_icu, r.room_number, r.ward_name
            FROM beds b
            JOIN rooms r ON r.id = b.room_id
            ORDER BY r.ward_name, b.bed_number ASC
        """)
        if not bed_df.empty:
            cols = st.columns(4)
            for idx, row in bed_df.head(16).iterrows():
                with cols[idx % 4]:
                    status_color = "#f43f5e" if row['status'] == 'Occupied' else ("#10b981" if row['status'] == 'Available' else "#f59e0b")
                    icu_badge = "🔴 ICU" if row['is_icu'] else "🟢 Ward"
                    st.markdown(f"""
                        <div style="background: rgba(30,41,59,0.7); border:1px solid {status_color}; border-radius:8px; padding:10px; margin-bottom:10px;">
                            <div style="font-weight:bold; color:#f8fafc;">Bed {row['bed_number']}</div>
                            <div style="font-size:0.8rem; color:#94a3b8;">Room: {row['room_number']} ({row['ward_name']})</div>
                            <div style="font-size:0.75rem; margin-top:4px; color:{status_color}; font-weight:600;">{row['status']} | {icu_badge}</div>
                        </div>
                    """, unsafe_allow_html=True)

    with tab2:
        st.markdown("### ✍️ New Patient Admission Form")
        db = SessionLocal()
        patients = db.query(Patient).filter(Patient.status != "Admitted").all()
        doctors = db.query(Doctor).all()
        available_beds = db.query(Bed).filter(Bed.status == "Available").all()
        db.close()

        p_dict = {f"{p.patient_code} - {p.first_name} {p.last_name}": p.id for p in patients}
        d_dict = {f"Doc #{d.id} ({d.qualification})": d.id for d in doctors}
        b_dict = {f"Bed {b.bed_number} (ID #{b.id})": b.id for b in available_beds}

        with st.form("admission_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                sel_patient_str = st.selectbox("Select Patient*", list(p_dict.keys()) if p_dict else ["No Registered Patients"])
                sel_bed_str = st.selectbox("Assign Available Bed*", list(b_dict.keys()) if b_dict else ["No Available Beds"])
                adm_type = st.selectbox("Admission Type*", ["Normal", "Emergency", "Operation", "Transfer"])
            with c2:
                sel_doctor_str = st.selectbox("Attending Doctor*", list(d_dict.keys()) if d_dict else ["No Doctors Available"])
                exp_dis_date = st.date_input("Expected Discharge Date", value=datetime.date.today() + datetime.timedelta(days=5))
                reason = st.text_area("Admission Diagnosis / Reason", placeholder="Diagnosis notes...")

            submit_adm = st.form_submit_button("Confirm & Process Admission", use_container_width=True)

            if submit_adm and p_dict and b_dict and d_dict:
                p_id = p_dict[sel_patient_str]
                b_id = b_dict[sel_bed_str]
                d_id = d_dict[sel_doctor_str]

                db = SessionLocal()
                try:
                    adm = Admission(
                        patient_id=p_id,
                        doctor_id=d_id,
                        bed_id=b_id,
                        admission_date=datetime.datetime.now(),
                        expected_discharge_date=datetime.datetime.combine(exp_dis_date, datetime.time.min),
                        admission_type=adm_type,
                        status="Admitted",
                        reason=reason
                    )
                    db.add(adm)

                    # Update Bed Status & Patient Status
                    bed_obj = db.query(Bed).filter(Bed.id == b_id).first()
                    if bed_obj:
                        bed_obj.status = "Occupied"

                    pat_obj = db.query(Patient).filter(Patient.id == p_id).first()
                    if pat_obj:
                        pat_obj.status = "Admitted"

                    db.commit()
                    st.success("Patient admitted successfully and bed assigned!")
                finally:
                    db.close()
