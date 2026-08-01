import streamlit as st
import pandas as pd
from database.database import run_query, SessionLocal
from database.models import Medicine
from utils.helpers import generate_barcode

def render_pharmacy():
    st.markdown("## 💊 Pharmacy & Inventory Management")
    st.caption("Drug stock tracking, low stock alerts, expiry dates, and barcode labels")

    tab1, tab2 = st.tabs(["📦 Drug Inventory", "🏷️ Medicine Barcode Label Generator"])

    with tab1:
        st.markdown("### ⚠️ Low Stock Alerts")
        low_stock_df = run_query("""
            SELECT id, name, category, stock_quantity, reorder_level, expiry_date, supplier_name
            FROM medicines
            WHERE stock_quantity <= reorder_level
        """)

        if not low_stock_df.empty:
            st.error(f"🚨 ALERT: {len(low_stock_df)} items are at or below reorder level!")
            st.dataframe(low_stock_df, use_container_width=True)
        else:
            st.success("✅ All medicine stocks are healthy!")

        st.markdown("### 💊 Complete Medicine Stock Directory")
        all_meds = run_query("SELECT * FROM medicines ORDER BY stock_quantity ASC")
        st.dataframe(all_meds, use_container_width=True)

    with tab2:
        st.markdown("### 🏷️ Medicine Barcode Generator")
        all_meds = run_query("SELECT id, name, barcode FROM medicines")
        if not all_meds.empty:
            med_dict = {f"{m['name']} (Barcode: {m['barcode']})": m['barcode'] for _, m in all_meds.iterrows()}
            sel_med = st.selectbox("Select Medicine to Generate Barcode", list(med_dict.keys()))
            b_code = med_dict[sel_med]

            b_bytes = generate_barcode(b_code)
            st.image(b_bytes, caption=f"Code128 Barcode: {b_code}", width=300)
