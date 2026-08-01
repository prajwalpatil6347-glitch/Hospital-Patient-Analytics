import streamlit as st
import pandas as pd
import datetime
from database.database import SessionLocal, run_query
from database.models import Patient, AuditLog
from utils.helpers import generate_qr_code
from utils.export import export_to_excel, export_to_csv

def render_patients():
    st.markdown("## 👨‍👩‍👧‍👦 Patient Management & Directory")
    st.caption("Register, update, search, and manage comprehensive patient medical profiles")

    tab1, tab2, tab3 = st.tabs(["📋 Patient Directory", "➕ Register New Patient", "🎴 Patient Digital QR Card"])

    # --- TAB 1: DIRECTORY & SEARCH ---
    with tab1:
        c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
        with c1:
            search_query = st.text_input("🔍 Search Patient", placeholder="Enter Name, Code (e.g. PAT-10001), or Phone...")
        with c2:
            filter_gender = st.selectbox("Gender Filter", ["All", "Male", "Female"])
        with c3:
            filter_blood = st.selectbox("Blood Group", ["All", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"])
        with c4:
            filter_status = st.selectbox("Status", ["All", "Registered", "Admitted", "Discharged", "Outpatient"])

        # Query construction
        sql = "SELECT id, patient_code, first_name, last_name, age, gender, blood_group, phone, city, state, insurance_provider, status FROM patients WHERE 1=1"
        params = {}

        if search_query:
            sql += " AND (first_name LIKE :q OR last_name LIKE :q OR patient_code LIKE :q OR phone LIKE :q)"
            params['q'] = f"%{search_query}%"
        if filter_gender != "All":
            sql += " AND gender = :gender"
            params['gender'] = filter_gender
        if filter_blood != "All":
            sql += " AND blood_group = :blood"
            params['blood'] = filter_blood
        if filter_status != "All":
            sql += " AND status = :status"
            params['status'] = filter_status

        sql += " ORDER BY id DESC"

        df_patients = run_query(sql, params)

        st.markdown(f"**Total Records Found:** `{len(df_patients)}`")
        st.dataframe(df_patients, use_container_width=True, height=400)

        # Export Options
        col_ex1, col_ex2 = st.columns(2)
        with col_ex1:
            st.download_button(
                "📥 Export Directory to CSV",
                data=export_to_csv(df_patients),
                file_name="patient_directory.csv",
                mime="text/csv",
                use_container_width=True
            )
        with col_ex2:
            excel_bytes = export_to_excel({"Patients": df_patients})
            st.download_button(
                "📊 Export Directory to Excel",
                data=excel_bytes,
                file_name="patient_directory.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

    # --- TAB 2: REGISTER NEW PATIENT ---
    with tab2:
        st.markdown("### 📝 New Patient Registration Form")
        with st.form("reg_patient_form", clear_on_submit=True):
            r1c1, r1c2, r1c3 = st.columns(3)
            with r1c1:
                fn = st.text_input("First Name*", placeholder="e.g. John")
                ln = st.text_input("Last Name*", placeholder="e.g. Doe")
                dob = st.date_input("Date of Birth*", value=datetime.date(1990, 1, 1))
            with r1c2:
                gender = st.selectbox("Gender*", ["Male", "Female", "Other"])
                blood = st.selectbox("Blood Group*", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"])
                phone = st.text_input("Phone Number*", placeholder="+1-555-0199")
            with r1c3:
                email = st.text_input("Email Address", placeholder="john.doe@example.com")
                city = st.text_input("City*", placeholder="New York")
                state = st.text_input("State*", placeholder="NY")

            r2c1, r2c2 = st.columns(2)
            with r2c1:
                ins_prov = st.selectbox("Insurance Provider", ["None", "BlueCross", "Aetna", "UnitedHealth", "Cigna", "Kaiser", "Medicare"])
                ins_num = st.text_input("Insurance Policy Number", placeholder="POL-123456")
            with r2c2:
                med_hist = st.text_area("Medical History", placeholder="e.g. Hypertension, Asthma")
                allergies = st.text_area("Allergies", placeholder="e.g. Penicillin, Peanuts")

            submit_reg = st.form_submit_button("Submit Patient Registration", use_container_width=True)

            if submit_reg:
                if not fn or not ln or not phone:
                    st.error("Please fill in all required fields (First Name, Last Name, Phone).")
                else:
                    db = SessionLocal()
                    try:
                        count = db.query(Patient).count()
                        p_code = f"PAT-{10001 + count}"
                        age = datetime.date.today().year - dob.year

                        new_p = Patient(
                            patient_code=p_code,
                            first_name=fn,
                            last_name=ln,
                            age=age,
                            gender=gender,
                            date_of_birth=dob,
                            blood_group=blood,
                            phone=phone,
                            email=email,
                            city=city,
                            state=state,
                            insurance_provider=ins_prov,
                            insurance_number=ins_num,
                            medical_history=med_hist,
                            allergies=allergies,
                            status="Registered"
                        )
                        db.add(new_p)
                        db.commit()
                        st.success(f"Patient registered successfully! Generated Patient ID: **{p_code}**")
                    finally:
                        db.close()

    # --- TAB 3: QR HEALTH CARD ---
    with tab3:
        st.markdown("### 🎴 Digital QR Patient Identification Card")
        db = SessionLocal()
        p_list = db.query(Patient).order_by(Patient.id.desc()).limit(100).all()
        db.close()

        if p_list:
            selected_pat_str = st.selectbox("Select Patient", [f"{p.patient_code} - {p.first_name} {p.last_name}" for p in p_list])
            p_code_sel = selected_pat_str.split(" - ")[0]

            pat_df = run_query("SELECT * FROM patients WHERE patient_code = :code", {"code": p_code_sel})
            if not pat_df.empty:
                p_rec = pat_df.iloc[0]
                
                qr_payload = f"PATIENT CODE: {p_rec['patient_code']}\nNAME: {p_rec['first_name']} {p_rec['last_name']}\nBLOOD: {p_rec['blood_group']}\nPHONE: {p_rec['phone']}\nINSURANCE: {p_rec['insurance_provider']}"
                qr_bytes = generate_qr_code(qr_payload)

                col_q1, col_q2 = st.columns([1, 2])
                with col_q1:
                    st.image(qr_bytes, caption=f"QR Badge for {p_rec['patient_code']}", width=220)
                with col_q2:
                    st.markdown(f"""
                        <div class="glass-container">
                            <h3 style="color:#38bdf8;">{p_rec['first_name']} {p_rec['last_name']}</h3>
                            <p><b>Patient Code:</b> {p_rec['patient_code']}</p>
                            <p><b>Age / Gender:</b> {p_rec['age']} yrs / {p_rec['gender']}</p>
                            <p><b>Blood Group:</b> <span class="badge-discharged">{p_rec['blood_group']}</span></p>
                            <p><b>Emergency Contact:</b> {p_rec['phone']}</p>
                            <p><b>Medical History:</b> {p_rec['medical_history'] or 'None Recorded'}</p>
                        </div>
                    """, unsafe_allow_html=True)
