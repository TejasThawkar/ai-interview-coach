
import streamlit as st

from config import APP_TITLE, APP_ICON
from components.sidebar import render_sidebar
from components.dashboard import render_dashboard


st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

render_sidebar()
render_dashboard()
