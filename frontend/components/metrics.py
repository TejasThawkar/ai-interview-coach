
import streamlit as st


def render_metric_card(title, value, description):
    st.metric(
        label=title,
        value=value,
        delta=description,
    )
