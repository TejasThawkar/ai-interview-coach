
import streamlit as st
from datetime import datetime

from services.api_client import (
    get_all_interviews,
    get_interview_history,
    resume_interview,
    get_interview_evaluation_summary,
)


st.set_page_config(
    page_title="Interview History | AI Interview Coach",
    page_icon="📚",
    layout="wide",
)

st.title("📚 Interview History")
st.caption("Review your previous interview sessions and performance.")

# Fetch all saved interviews
try:
    interviews = get_all_interviews()
except RuntimeError as error:
    st.error(str(error))
    st.stop()

if not interviews:
    st.info("No interview sessions found. Start your first interview!")
    st.stop()

# Summary metrics
total = len(interviews)
completed = sum(
    1 for item in interviews
    if item.get("status") == "completed"
)
in_progress = total - completed

col1, col2, col3 = st.columns(3)

col1.metric("Total Interviews", total)
col2.metric("Completed", completed)
col3.metric("In Progress", in_progress)

st.divider()

# Filters
st.subheader("Your Sessions")

filter_col1, filter_col2 = st.columns(2)

with filter_col1:
    domains = sorted({
        item.get("domain", "Unknown")
        for item in interviews
    })

    selected_domain = st.selectbox(
        "Filter by Domain",
        ["All Domains"] + domains,
    )

with filter_col2:
    selected_status = st.selectbox(
        "Filter by Status",
        ["All", "completed", "in_progress"],
    )

filtered = interviews

if selected_domain != "All Domains":
    filtered = [
        item for item in filtered
        if item.get("domain") == selected_domain
    ]

if selected_status != "All":
    filtered = [
        item for item in filtered
        if item.get("status") == selected_status
    ]

st.caption(f"Showing {len(filtered)} of {total} interviews")

# Interview selection
if filtered:
    def format_interview(item):
        created = item.get("created_at")

        if created:
            try:
                created = datetime.fromisoformat(
                    created
                ).strftime("%d %b %Y, %I:%M %p")
            except ValueError:
                pass
        else:
            created = "Date unavailable"

        return (
            f"{item.get('domain', 'Unknown')} | "
            f"{item.get('experience', 'N/A')} | "
            f"{created} | "
            f"{item.get('status', 'unknown').replace('_', ' ').title()}"
        )

    selected_label = st.selectbox(
        "Select an interview to view details",
        options=[format_interview(item) for item in filtered],
    )

    selected_index = [
        format_interview(item) for item in filtered
    ].index(selected_label)

    selected_interview = filtered[selected_index]

    st.divider()
    st.subheader("Selected Interview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("**Domain**")
        st.write(selected_interview.get("domain", "N/A"))

    with col2:
        st.markdown("**Experience**")
        st.write(selected_interview.get("experience", "N/A"))

    with col3:
        st.markdown("**Status**")
        status = selected_interview.get("status", "unknown")

        if status == "completed":
            st.success("Completed")
        else:
            st.info("In Progress")

    st.caption(
        f"Interview ID: {selected_interview.get('interview_id')}"
    )



    action_col1, action_col2, action_col3 = st.columns(3)

    with action_col1:
        if st.button(
            "View Interview Details",
            use_container_width=True,
        ):
            try:
                history = get_interview_history(
                    selected_interview["interview_id"]
                )

                st.session_state["selected_interview_history"] = history
                st.session_state["selected_history_id"] = (
                    selected_interview["interview_id"]
                )

                st.success("Interview history loaded.")

            except RuntimeError as error:
                st.error(str(error))

    with action_col2:
        if selected_interview.get("status") == "in_progress":
            if st.button(
                "▶ Resume Interview",
                type="primary",
                use_container_width=True,
            ):
                interview_id = selected_interview["interview_id"]

                try:
                    with st.spinner("Restoring your interview session..."):
                        result = resume_interview(interview_id)
                        history = get_interview_history(interview_id)

                        st.session_state.interview_id = result["interview_id"]
                        st.session_state.domain = result["domain"]
                        st.session_state.experience = result["experience"]
                        st.session_state.current_question = result["current_question"]

                        chat_history = []

                        for answer in history.get("answer_history", []):
                            chat_history.append({
                                "role": "assistant",
                                "content": answer["question"],
                            })

                            chat_history.append({
                                "role": "user",
                                "content": answer["candidate_answer"],
                            })

                        chat_history.append({
                            "role": "assistant",
                            "content": result["current_question"],
                        })

                        st.session_state.chat_history = chat_history
                        st.session_state.latest_answer_id = None
                        st.session_state.confirm_completion = False
                        st.session_state.complete_requested = False

                        st.session_state.pop(
                            "selected_interview_history", None
                        )
                        st.session_state.pop(
                            "selected_history_id", None
                        )

                    st.switch_page("pages/2_Live_Interview.py")

                except RuntimeError as error:
                    st.error(str(error))

    with action_col3:
        if selected_interview.get("status") == "completed":
            if st.button(
                "📊 Performance Summary",
                type="primary",
                use_container_width=True,
            ):
                try:
                    with st.spinner("Generating performance summary..."):
                        summary = get_interview_evaluation_summary(
                            selected_interview["interview_id"]
                        )

                    st.session_state["selected_evaluation_summary"] = summary
                    st.session_state["selected_summary_id"] = (
                        selected_interview["interview_id"]
                    )

                except RuntimeError as error:
                    st.error(str(error))


    # Display performance summary for the selected interview.
    if (
        st.session_state.get("selected_summary_id")
        == selected_interview.get("interview_id")
    ):
        summary = st.session_state["selected_evaluation_summary"]

        st.divider()
        st.subheader("📊 Interview Performance Summary")

        score_col1, score_col2, score_col3 = st.columns(3)

        score_col1.metric(
            "Overall Score",
            f"{summary['overall_score']}/10",
        )

        score_col2.metric(
            "Technical Accuracy",
            f"{summary['technical_accuracy']}/10",
        )

        score_col3.metric(
            "Explanation Quality",
            f"{summary['explanation_quality']}/10",
        )

        st.caption(
            f"Evaluated {summary['evaluated_questions']} out of "
            f"{summary['total_questions']} questions."
        )

        if summary["evaluated_questions"] < summary["total_questions"]:
            st.info(
                "This score is based only on evaluated answers. "
                "Some interview answers have not been evaluated yet."
            )

        st.divider()

        result_col1, result_col2 = st.columns(2)

        with result_col1:
            st.markdown("### 💪 Strengths")

            if summary["strengths"]:
                for item in summary["strengths"]:
                    st.markdown(f"- {item}")
            else:
                st.info("No strengths recorded yet.")

        with result_col2:
            st.markdown("### 🎯 Areas to Improve")

            if summary["weaknesses"]:
                for item in summary["weaknesses"]:
                    st.markdown(f"- {item}")
            else:
                st.info("No weaknesses recorded yet.")

        st.markdown("### 🚀 Improvement Suggestions")

        if summary["improvement_suggestions"]:
            for index, suggestion in enumerate(
                summary["improvement_suggestions"], start=1
            ):
                st.markdown(f"{index}. {suggestion}")
        else:
            st.info("No improvement suggestions recorded yet.")
