import os
import streamlit as st

# 1. Streamlit Page Config MUST be the very first Streamlit command
st.set_page_config(
    page_title="Hospital Patient Analytics System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

import config
from utils.auth import init_session_state, login_form
from utils.helpers import get_ai_chatbot_response

# 2. Inject Custom CSS
css_path = os.path.join(config.ASSETS_DIR, "css", "style.css")
if os.path.exists(css_path):
    with open(css_path, "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# 3. Initialize Session State
init_session_state()

# 4. Check Authentication
if not st.session_state.authenticated:
    login_form()
else:
    # 5. Sidebar Navigation & User Info
    user = st.session_state.user
    with st.sidebar:
        st.markdown(f"""
            <div style="text-align: center; padding: 15px 0; border-bottom: 1px solid rgba(255,255,255,0.1); margin-bottom: 15px;">
                <h3 style="color: #38bdf8; margin: 0;">🏥 Hospital Analytics</h3>
                <p style="color: #94a3b8; font-size: 0.8rem; margin-top: 5px;">v{config.APP_VERSION}</p>
                <div style="background: rgba(56, 189, 248, 0.15); border: 1px solid #38bdf8; color: #38bdf8; border-radius: 20px; padding: 4px 12px; display: inline-block; font-size: 0.8rem; margin-top: 8px; font-weight: 600;">
                    👤 {user['full_name']} ({user['role']})
                </div>
            </div>
        """, unsafe_allow_html=True)

        page_selection = st.radio(
            "Navigation Menu",
            [
                "📊 Dashboard",
                "👨‍👩‍👧‍👦 Patients",
                "👨‍⚕️ Doctors",
                "📅 Appointments",
                "🛏️ Admissions & Wards",
                "💳 Billing & Invoices",
                "💊 Pharmacy",
                "🔬 Laboratory",
                "📈 Business Analytics",
                "🤖 ML Predictions",
                "📄 Reports & Exports",
                "⚙️ System Settings"
            ]
        )

        st.markdown("---")

        # Sidebar Bonus Heuristic AI Chatbot Assistant Widget
        with st.expander("🤖 AI Health Assistant Chatbot", expanded=False):
            chat_input = st.text_input("Ask a clinical query...", placeholder="e.g. fever symptoms, visiting hours")
            if chat_input:
                bot_reply = get_ai_chatbot_response(chat_input)
                st.markdown(bot_reply)

        if st.button("🚪 Sign Out", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user = None
            st.rerun()

    # 6. Page Routing
    if "Dashboard" in page_selection:
        from pages.dashboard import render_dashboard
        render_dashboard()
    elif "Patients" in page_selection:
        from pages.patients import render_patients
        render_patients()
    elif "Doctors" in page_selection:
        from pages.doctors import render_doctors
        render_doctors()
    elif "Appointments" in page_selection:
        from pages.appointments import render_appointments
        render_appointments()
    elif "Admissions" in page_selection:
        from pages.admissions import render_admissions
        render_admissions()
    elif "Billing" in page_selection:
        from pages.billing import render_billing
        render_billing()
    elif "Pharmacy" in page_selection:
        from pages.pharmacy import render_pharmacy
        render_pharmacy()
    elif "Laboratory" in page_selection:
        from pages.laboratory import render_laboratory
        render_laboratory()
    elif "Business Analytics" in page_selection:
        from pages.analytics import render_analytics
        render_analytics()
    elif "ML Predictions" in page_selection:
        from pages.ml_predictions import render_ml_predictions
        render_ml_predictions()
    elif "Reports" in page_selection:
        from pages.reports import render_reports
        render_reports()
    elif "Settings" in page_selection:
        from pages.settings import render_settings
        render_settings()
