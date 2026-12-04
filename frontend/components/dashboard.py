
from datetime import datetime
import streamlit as st

from components.metrics import render_metric_card
from services.api_client import (
    get_all_interviews,
    get_interview_evaluation_summary,
)


def _format_created_at(value: str | None) -> str:
    if not value:
        return "Date unavailable"
    try:
        return datetime.fromisoformat(value).strftime("%d %b %Y, %I:%M %p")
    except ValueError:
        return value


def render_dashboard():
    st.title("Welcome to AI Interview Coach 👋")

    st.write(
        "Prepare smarter, practise confidently, "
        "and improve your technical interview skills."
    )

    st.divider()

    interviews = []
    api_error = None
    try:
        interviews = get_all_interviews()
    except RuntimeError as error:
        api_error = str(error)

    total_interviews = len(interviews)
    completed_interviews = sum(
        1 for item in interviews if item.get("status") == "completed"
    )
    in_progress_interviews = total_interviews - completed_interviews

    scores = []
    for item in interviews[:20]:
        try:
            summary = get_interview_evaluation_summary(item["interview_id"])
            if summary.get("evaluated_questions", 0) > 0:
                scores.append(summary["overall_score"])
        except RuntimeError:
            continue

    avg_score_label = (
        f"{round(sum(scores) / len(scores), 1)}/10" if scores else "N/A"
    )
    avg_score_desc = (
        f"Across {len(scores)} evaluated session(s)"
        if scores
        else "No evaluations yet"
    )

    st.subheader("Your Preparation Overview")

    if api_error:
        st.warning(f"Backend API unavailable: {api_error}")

    col1, col2, col3 = st.columns(3)

    with col1:
        render_metric_card(
            "Total Interviews",
            str(total_interviews),
            f"{in_progress_interviews} in progress"
            if total_interviews
            else "Start your first",
        )

    with col2:
        render_metric_card("Average Score", avg_score_label, avg_score_desc)

    with col3:
        render_metric_card(
            "Completed Interviews",
            str(completed_interviews),
            "Great momentum!" if completed_interviews else "Keep practising",
        )

    st.divider()

    left, right = st.columns([2, 1])

    with left:
        st.subheader("Recent Activity")
        if not interviews:
            st.info(
                "No interviews yet. Start your first mock interview "
                "to see your progress here."
            )
        else:
            for item in interviews[:5]:
                status_label = (
                    item.get("status", "unknown").replace("_", " ").title()
                )
                created_label = _format_created_at(item.get("created_at"))
                with st.container(border=True):
                    st.markdown(
                        f"**{item.get('domain', 'Unknown')}** · "
                        f"{item.get('experience', 'N/A')}"
                    )
                    st.caption(
                        f"Status: {status_label} | Started: {created_label}"
                    )

    with right:
        st.subheader("Quick Start")
        st.write("Ready to practise?")

        if st.button("Start New Interview", use_container_width=True):
            st.switch_page("pages/1_Interview_Setup.py")

        st.caption("Choose your domain and experience level to begin.")
