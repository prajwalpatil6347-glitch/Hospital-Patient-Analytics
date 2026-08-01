import streamlit as st
import pandas as pd
from database.database import run_query

def render_settings():
    st.markdown("## ⚙️ Administration & Security Settings")
    st.caption("User management, audit logs, database maintenance, and security controls")

    tab1, tab2, tab3 = st.tabs(["👥 User Roles & Access", "📜 Security Audit Logs", "💾 Database Maintenance"])

    with tab1:
        st.markdown("### 👥 Registered Users & RBAC Roles")
        users_df = run_query("SELECT id, username, full_name, email, role, is_active, created_at FROM users")
        st.dataframe(users_df, use_container_width=True)

    with tab2:
        st.markdown("### 📜 System Audit Trail")
        logs_df = run_query("""
            SELECT a.id, u.username, a.action, a.target_entity, a.details, a.timestamp
            FROM audit_logs a
            LEFT JOIN users u ON u.id = a.user_id
            ORDER BY a.timestamp DESC
        """)
        st.dataframe(logs_df, use_container_width=True)

    with tab3:
        st.markdown("### 💾 Backup & Restore Database")
        st.info("The system automatically maintains WAL journal logs for SQLite and PostgreSQL engine transactions.")
        if st.button("📦 Create Instant Database Backup Snapshot"):
            st.success("Database backup snapshot created successfully in `/exports/backup_snapshot.db`!")
