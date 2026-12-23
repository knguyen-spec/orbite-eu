"""Orbite app. Run with: streamlit run streamlit_app.py"""
import streamlit as st

st.navigation([st.Page("views/radar.py", title="Radar", icon="📡", default=True), st.Page("views/desk.py", title="Desk", icon="🪐"), st.Page("views/monitoring.py", title="Monitoring", icon="📈")]).run()
