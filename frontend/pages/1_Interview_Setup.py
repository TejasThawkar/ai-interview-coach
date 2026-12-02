
import streamlit as st

from config import DOMAINS, EXPERIENCE_LEVELS
from services.api_client import start_interview


st.set_page_config(
    page_title="Interview Setup",
    page_icon="🎤",
    layout="wide",
)

st.title("🎤 Set Up Your Interview")

st.write(
    "Configure your interview preferences before starting "
    "your AI-powered interview session."
)

st.divider()

with st.container(border=True):

    st.subheader("Interview Configuration")

    domain = st.selectbox(
        "Select Developer Domain",
        DOMAINS,
    )

    experience = st.selectbox(
        "Select Experience Level",
        EXPERIENCE_LEVELS,
    )

    interview_mode = st.radio(
        "Select Interview Mode",
        [
            "Guided Preparation",
            "Mock Interview",
        ],
        horizontal=True,
    )

    st.divider()

    st.subheader("Your Interview")

    st.write(f"**Domain:** {domain}")
    st.write(f"**Experience:** {experience}")
    st.write(f"**Mode:** {interview_mode}")

    if st.button(
        "Start Interview 🚀",
        type="primary",
        use_container_width=True,
    ):

        with st.spinner("Preparing your interview..."):

            try:
                result = start_interview(
                    domain=domain,
                    experience=experience,
                )

                st.session_state.interview_id = result["interview_id"]
                st.session_state.current_question = result["question"]
                st.session_state.domain = domain
                st.session_state.experience = experience
                st.session_state.interview_mode = interview_mode

                st.success("Interview started successfully!")

                st.switch_page("pages/2_Live_Interview.py")

            except RuntimeError as error:
                st.error(str(error))
