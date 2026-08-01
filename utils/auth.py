import hashlib
import streamlit as st
from database.database import SessionLocal
from database.models import User, AuditLog

def hash_password(password: str) -> str:
    """Hash password using SHA-256 with static salt."""
    return hashlib.sha256(f"salt_2026_{password}".encode('utf-8')).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    """Verify password against stored hash."""
    return hash_password(password) == hashed

def authenticate_user(username, password):
    """Authenticate user credentials and return user object if valid."""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == username, User.is_active == True).first()
        if user and verify_password(password, user.password_hash):
            # Log audit
            log = AuditLog(user_id=user.id, action="User Login", target_entity="User", details=f"User {user.username} logged in")
            db.add(log)
            db.commit()
            return {
                "id": user.id,
                "username": user.username,
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role
            }
        return None
    finally:
        db.close()

def init_session_state():
    """Ensure session state variables exist."""
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "user" not in st.session_state:
        st.session_state.user = None
    if "current_page" not in st.session_state:
        st.session_state.current_page = "Dashboard"

def login_form():
    """Render sleek login form."""
    st.markdown("""
        <div style="max-width: 400px; margin: 40px auto; padding: 30px; background: rgba(30,41,59,0.8); border-radius: 16px; border: 1px solid rgba(255,255,255,0.1); text-align: center;">
            <h2 style="color: #38bdf8; margin-bottom: 10px;">🏥 Hospital Analytics</h2>
            <p style="color: #94a3b8; font-size: 0.9rem;">Secure Authentication Portal</p>
        </div>
    """, unsafe_allow_html=True)

    with st.form("login_form", clear_on_submit=True):
        username = st.text_input("Username", placeholder="e.g. admin or doctor1")
        password = st.text_input("Password", type="password", placeholder="Enter password")
        submitted = st.form_submit_button("Sign In", use_container_width=True)

        if submitted:
            user = authenticate_user(username, password)
            if user:
                st.session_state.authenticated = True
                st.session_state.user = user
                st.success(f"Welcome back, {user['full_name']}!")
                st.rerun()
            else:
                st.error("Invalid username or password.")

def check_permission(allowed_roles):
    """Decorator / helper to guard pages by user role."""
    if not st.session_state.get("authenticated"):
        return False
    user_role = st.session_state.user.get("role")
    if "Admin" in allowed_roles or user_role in allowed_roles:
        return True
    return False
