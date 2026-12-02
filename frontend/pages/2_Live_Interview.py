
import streamlit as st

from services.api_client import (
    submit_answer,
    complete_interview,
)


st.title("🎤 Live Interview")

if st.session_state.get("interview_completed", False):
    st.success("Your interview has been completed successfully!")

    if st.button("Go to Interview History", type="primary"):
        st.session_state.interview_completed = False
        st.switch_page("pages/4_Interview_History.py")

    st.stop()


# --------------------------------------------------
# Check active interview
# --------------------------------------------------

if "interview_id" not in st.session_state:
    st.warning("No active interview found. Please start an interview first.")

    if st.button("Go to Interview Setup"):
        st.switch_page("pages/1_Interview_Setup.py")

    st.stop()


# --------------------------------------------------
# Handle completed interview state
# --------------------------------------------------




# --------------------------------------------------
# Interview information
# --------------------------------------------------

st.caption(
    f"Domain: {st.session_state.domain} | "
    f"Experience: {st.session_state.experience}"
)

st.divider()


# --------------------------------------------------
# Initialize conversation history
# --------------------------------------------------

if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {
            "role": "assistant",
            "content": st.session_state.current_question,
        }
    ]


# --------------------------------------------------
# Display conversation
# --------------------------------------------------

st.subheader("Interview Conversation")

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.write(message["content"])


st.divider()


# --------------------------------------------------
# Answer submission
# --------------------------------------------------

st.subheader("Your Answer")

with st.form("answer_form", clear_on_submit=True):

    candidate_answer = st.text_area(
        "Type your answer here",
        placeholder="Explain your answer in detail...",
        height=180,
    )

    submitted = st.form_submit_button(
        "Submit Answer",
        type="primary",
        use_container_width=True,
    )


if submitted:

    if not candidate_answer.strip():
        st.warning("Please enter an answer before submitting.")

    else:
        with st.spinner(
            "Evaluating your response and preparing the next question..."
        ):
            try:
                result = submit_answer(
                    interview_id=st.session_state.interview_id,
                    candidate_answer=candidate_answer,
                )

                st.session_state.chat_history.append({
                    "role": "user",
                    "content": candidate_answer,
                })

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": result["next_question"],
                })

                st.session_state.current_question = result["next_question"]
                st.session_state.latest_answer_id = result["answer_id"]

                st.rerun()

            except RuntimeError as error:
                st.error(str(error))


st.divider()


# --------------------------------------------------
# Complete interview
# --------------------------------------------------

st.subheader("Finish Interview")

if st.button("Complete Interview", type="secondary"):
    st.session_state.confirm_completion = True


if st.session_state.get("confirm_completion", False):

    st.warning(
        "Are you sure you want to complete this interview? "
        "You will no longer be able to submit answers."
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button("Confirm Completion", type="primary"):

            try:
                with st.spinner("Completing your interview..."):

                    result = complete_interview(
                        st.session_state.interview_id
                    )

                # Update frontend state.
                st.session_state.confirm_completion = False
                st.session_state.interview_completed = True

                # Remove active interview state.
                st.session_state.pop("interview_id", None)
                st.session_state.pop("current_question", None)
                st.session_state.pop("chat_history", None)
                st.session_state.pop("latest_answer_id", None)
                st.session_state.pop("domain", None)
                st.session_state.pop("experience", None)

                st.success(result["message"])
                st.rerun()

            except RuntimeError as error:
                st.error(str(error))

    with col2:

        if st.button("Cancel"):
            st.session_state.confirm_completion = False
            st.rerun()


# --------------------------------------------------
# Evaluate latest answer
# --------------------------------------------------

if st.session_state.get("latest_answer_id"):

    if st.button("Evaluate Latest Answer 📊"):
        st.switch_page("pages/3_Evaluation.py")
