
import streamlit as st


def render_sidebar():
    with st.sidebar:
        st.title("🎯 Interview Coach")
        st.caption("Your personal AI interview partner")

        st.divider()

        st.page_link("app.py", label="Dashboard", icon="🏠")
        st.page_link(
            "pages/1_Interview_Setup.py",
            label="Start Interview",
            icon="🎤",
        )
        st.page_link(
            "pages/2_Live_Interview.py",
            label="Live Interview",
            icon="💬",
        )
        st.page_link(
            "pages/3_Evaluation.py",
            label="Evaluation",
            icon="📊",
        )
        st.page_link(
            "pages/4_Interview_History.py",
            label="Interview History",
            icon="📚",
        )
        st.page_link(
            "pages/5_Preparation_Roadmap.py",
            label="Preparation Roadmap",
            icon="🗺️",
        )
        st.page_link(
            "pages/6_Guided_Learning.py",
            label="Guided Learning",
            icon="📖",
        )
        st.page_link(
            "pages/7_Personal_Knowledge_Base.py",
            label="Personal Knowledge Base",
            icon="🧠",
        )

        st.divider()

        st.caption("AI Interview Coach v1.0")
        st.caption("Powered by ADK + Gemini + Ollama")
