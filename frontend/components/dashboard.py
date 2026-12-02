
import streamlit as st

from components.metrics import render_metric_card

def render_dashboard():
    st.title("Welcome to AI Interview Coach 👋")

    st.write(
        "Prepare smarter, practise confidently, "
        "and improve your technical interview skills."
    )

    st.divider()

    st.subheader("Your Preparation Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        render_metric_card("Total Interviews", "0", "Start your first")

    with col2:
        render_metric_card("Average Score", "N/A", "No evaluations yet")

    with col3:
        render_metric_card("Completed Interviews", "0", "Keep practising")

    st.divider()

    left, right = st.columns([2, 1])

    with left:
        st.subheader("Recent Activity")
        st.info(
            "No interviews yet. Start your first mock interview "
            "to see your progress here."
        )

    with right:
        st.subheader("Quick Start")
        st.write("Ready to practise?")

        if st.button("Start New Interview", use_container_width=True):
            st.switch_page("pages/1_Interview_Setup.py")

        st.caption("Choose your domain and experience level to begin.")
