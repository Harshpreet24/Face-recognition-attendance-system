"""
dashboard.py — Live Streamlit attendance dashboard
----------------------------------------------------
Run with:  streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from database import init_db, get_today_attendance, get_all_attendance, get_stats, export_to_csv

st.set_page_config(
    page_title="Attendance Dashboard",
    page_icon="🎓",
    layout="wide"
)

init_db()

st.title("🎓 Face Recognition Attendance System")
st.caption(f"OutriX AI Internship — Task 2  |  {datetime.now().strftime('%A, %d %B %Y')}")

st.divider()

stats = get_stats()

col1, col2, col3 = st.columns(3)
col1.metric("Present Today",     stats["today_count"])
col2.metric("Total Registered",  stats["total_persons"])
col3.metric("Unknown Alerts",    stats["unknown_alerts"])

st.divider()

tab1, tab2, tab3 = st.tabs(["Today's Attendance", "Full History", "Export"])

with tab1:
    st.subheader("Today's Attendance")
    rows = get_today_attendance()
    if rows:
        df = pd.DataFrame(rows)
        df = df[["name", "date", "time", "status"]]
        df.columns = ["Name", "Date", "Time", "Status"]
        st.dataframe(df, use_container_width=True)

        st.bar_chart(df["Name"].value_counts())
    else:
        st.info("No attendance recorded today yet. Start the camera system.")

    if st.button("🔄 Refresh"):
        st.rerun()

with tab2:
    st.subheader("Full Attendance History")
    rows = get_all_attendance()
    if rows:
        df = pd.DataFrame(rows)
        df = df[["name", "date", "time", "status"]]
        df.columns = ["Name", "Date", "Time", "Status"]

        names = ["All"] + sorted(df["Name"].unique().tolist())
        selected = st.selectbox("Filter by person", names)
        if selected != "All":
            df = df[df["Name"] == selected]

        st.dataframe(df, use_container_width=True)
    else:
        st.info("No attendance records found.")

with tab3:
    st.subheader("Export Attendance to CSV")
    if st.button("⬇️ Export CSV"):
        success = export_to_csv("attendance_export.csv")
        if success:
            with open("attendance_export.csv", "rb") as f:
                st.download_button(
                    label="📥 Download attendance_export.csv",
                    data=f,
                    file_name="attendance_export.csv",
                    mime="text/csv"
                )
        else:
            st.warning("No records to export yet.")

st.divider()
st.caption("Built with InsightFace · OpenCV · SQLite · Streamlit")
