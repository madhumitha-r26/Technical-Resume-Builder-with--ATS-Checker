import streamlit as st

home = st.Page("resume_builder.py", title="Resume Builder", icon="📝", default=True)
ats = st.Page("ats_checker.py", title="ATS Score Checker", icon="💯")

pg = st.navigation([home, ats])
pg.run()