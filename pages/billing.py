import streamlit as st
import pandas as pd
import datetime
from database.database import run_query, SessionLocal
from database.models import Bill, Payment, Patient
from utils.export import generate_pdf_invoice, export_to_csv

def render_billing():
    st.markdown("## 💳 Billing & Financial Invoicing")
    st.caption("Manage patient bills, calculate insurance claims, and issue PDF invoices")

    tab1, tab2 = st.tabs(["📄 All Invoices & Receipts", "➕ Generate New Invoice"])

    with tab1:
        st.markdown("### 📋 Billing Records & Receipts")
        bills_df = run_query("""
            SELECT b.id as bill_id, b.bill_date, (p.first_name || ' ' || p.last_name) as patient_name,
                   p.patient_code, p.insurance_provider, b.total_amount, b.discount_amount,
                   b.insurance_coverage, b.net_payable, b.payment_status
            FROM bills b
            JOIN patients p ON p.id = b.patient_id
            ORDER BY b.id DESC
        """)

        if not bills_df.empty:
            st.dataframe(bills_df, use_container_width=True)

            st.markdown("### 🖨️ Generate & Download PDF Invoice")
            sel_bill_id = st.selectbox("Select Invoice Number to Download PDF", bills_df['bill_id'].tolist())
            
            bill_row = bills_df[bills_df['bill_id'] == sel_bill_id].iloc[0]
            
            # Fetch detailed charges for PDF
            det_df = run_query("SELECT consultation_fee, medicine_charges, lab_charges, room_charges, operation_charges, discount_amount, insurance_coverage, total_amount, net_payable FROM bills WHERE id = :id", {"id": int(sel_bill_id)})
            if not det_df.empty:
                det = det_df.iloc[0]
                invoice_data = {
                    "bill_id": sel_bill_id,
                    "bill_date": str(bill_row['bill_date']),
                    "patient_name": bill_row['patient_name'],
                    "patient_code": bill_row['patient_code'],
                    "doctor_name": "Dr. Marcus Thorne",
                    "insurance_provider": bill_row['insurance_provider'],
                    "consultation_fee": float(det['consultation_fee']),
                    "room_charges": float(det['room_charges']),
                    "medicine_charges": float(det['medicine_charges']),
                    "lab_charges": float(det['lab_charges']),
                    "operation_charges": float(det['operation_charges']),
                    "total_amount": float(det['total_amount']),
                    "discount_amount": float(det['discount_amount']),
                    "insurance_coverage": float(det['insurance_coverage']),
                    "net_payable": float(det['net_payable'])
                }

                pdf_bytes = generate_pdf_invoice(invoice_data)
                st.download_button(
                    label=f"📄 Download PDF Receipt for Invoice #{sel_bill_id}",
                    data=pdf_bytes,
                    file_name=f"Hospital_Invoice_{sel_bill_id}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
        else:
            st.info("No bills found.")

    with tab2:
        st.markdown("### ✍️ Generate New Patient Invoice")
        db = SessionLocal()
        patients = db.query(Patient).all()
        db.close()

        p_dict = {f"{p.patient_code} - {p.first_name} {p.last_name}": p.id for p in patients}

        with st.form("new_bill_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                sel_patient_str = st.selectbox("Select Patient*", list(p_dict.keys()) if p_dict else ["None"])
                consultation_fee = st.number_input("Consultation Fee ($)", value=500.0, step=50.0)
                room_charges = st.number_input("Room & Ward Charges ($)", value=1500.0, step=100.0)
                medicine_charges = st.number_input("Pharmacy Medicine Charges ($)", value=350.0, step=50.0)
            with c2:
                lab_charges = st.number_input("Laboratory Charges ($)", value=400.0, step=50.0)
                operation_charges = st.number_input("Surgical / Operation Charges ($)", value=0.0, step=500.0)
                discount_amount = st.number_input("Special Discount ($)", value=0.0, step=50.0)
                insurance_coverage = st.number_input("Insurance Claim Coverage ($)", value=0.0, step=100.0)

            submit_bill = st.form_submit_button("Calculate Net Payable & Create Bill", use_container_width=True)

            if submit_bill and p_dict:
                p_id = p_dict[sel_patient_str]
                total = consultation_fee + room_charges + medicine_charges + lab_charges + operation_charges
                net = max(total - discount_amount - insurance_coverage, 0.0)

                db = SessionLocal()
                try:
                    new_bill = Bill(
                        patient_id=p_id,
                        bill_date=datetime.datetime.now(),
                        consultation_fee=consultation_fee,
                        medicine_charges=medicine_charges,
                        lab_charges=lab_charges,
                        room_charges=room_charges,
                        operation_charges=operation_charges,
                        discount_amount=discount_amount,
                        insurance_coverage=insurance_coverage,
                        total_amount=total,
                        net_payable=net,
                        payment_status="Pending"
                    )
                    db.add(new_bill)
                    db.commit()
                    st.success(f"Bill created successfully! Total: **${total:,.2f}** | Net Payable: **${net:,.2f}**")
                finally:
                    db.close()
