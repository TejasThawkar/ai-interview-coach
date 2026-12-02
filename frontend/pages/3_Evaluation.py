
import streamlit as st

from services.api_client import evaluate_answer, generate_coaching

from services.api_client import get_interview_history

st.set_page_config(
    page_title="Answer Evaluation",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Interview Evaluation")
st.write("Review your technical performance and get personalized feedback.")

if "interview_id" not in st.session_state:
    st.warning("No interview session found. Start an interview first.")
    st.stop()

if "latest_answer_id" not in st.session_state:
    st.info("Submit an answer in the Live Interview page before requesting evaluation.")
    st.stop()

interview_id = st.session_state.interview_id
answer_id = st.session_state.latest_answer_id

# Normalize previously cached ProviderResult responses.
cached = st.session_state.get("evaluation_results", {}).get(answer_id)

if isinstance(cached, dict) and "evaluation" in cached:
    st.session_state.evaluation_results[answer_id] = cached["evaluation"]

# Store results separately for each answer.
if "evaluation_results" not in st.session_state:
    st.session_state.evaluation_results = {}

if "coaching_results" not in st.session_state:
    st.session_state.coaching_results = {}

evaluation = st.session_state.evaluation_results.get(answer_id)
coaching = st.session_state.coaching_results.get(answer_id)
# Normalize wrapped coaching responses from previous requests.
if isinstance(coaching, dict) and "coaching" in coaching:
    coaching = coaching["coaching"]
    st.session_state.coaching_results[answer_id] = coaching

# Recover previously saved results from SQLite.
# Recover missing evaluation or coaching independently from SQLite.

# Recover missing evaluation or coaching independently from SQLite.
if evaluation is None or coaching is None:
    try:
        history = get_interview_history(interview_id)

        for answer in history["answer_history"]:
            if answer["answer_id"] == answer_id:

                saved_evaluation = answer.get("evaluation")
                saved_coaching = answer.get("coaching")
                if isinstance(saved_coaching, dict) and "coaching" in saved_coaching:
                    saved_coaching = saved_coaching["coaching"]

                if evaluation is None and saved_evaluation is not None:
                    evaluation = saved_evaluation
                    st.session_state.evaluation_results[answer_id] = evaluation

                if coaching is None and saved_coaching is not None:
                    coaching = saved_coaching
                    st.session_state.coaching_results[answer_id] = coaching

                break

    except RuntimeError as error:
        st.error(str(error))
        st.stop()



st.subheader("Latest Answer")

st.caption(f"Answer ID: {answer_id}")

# Evaluate answer
if evaluation is None:
    if st.button("Evaluate My Answer", type="primary", use_container_width=True):
        with st.spinner("AI is evaluating your technical answer..."):
            try:
                result = evaluate_answer(interview_id, answer_id)

                # Normalize ProviderResult and direct evaluation responses.
                evaluation = result.get("evaluation", result)

                st.session_state.evaluation_results[answer_id] = evaluation

                st.rerun()
            except RuntimeError as error:
                st.error(str(error))

else:
    st.success("Your answer has been evaluated.")

    st.subheader("Performance Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Overall Score", f"{evaluation['score']}/10")

    with col2:
        st.metric("Technical Accuracy", f"{evaluation['technical_accuracy']}/10")

    with col3:
        st.metric("Explanation Quality", f"{evaluation['explanation_quality']}/10")

    st.progress(evaluation["score"] / 10)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Strengths")
        for item in evaluation["strengths"]:
            st.success(item)

    with col2:
        st.subheader("Areas to Improve")
        for item in evaluation["weaknesses"]:
            st.warning(item)

    st.subheader("Improvement Suggestions")

    for index, suggestion in enumerate(
        evaluation["improvement_suggestions"], start=1
    ):
        st.write(f"{index}. {suggestion}")

    st.subheader("Overall Feedback")
    st.info(evaluation["overall_feedback"])

    st.divider()


# Generate coaching
st.subheader("🤖 Personalized AI Coaching")

if coaching is None:
    if st.button(
        "Generate My Coaching",
        type="primary",
        use_container_width=True,
    ):
        with st.spinner(
            "Your AI Coach is preparing personalized recommendations..."
        ):
            try:
                result = generate_coaching(interview_id, answer_id)

                # Normalize the API response.
                coaching = result.get("coaching", result)

                st.session_state.coaching_results[answer_id] = coaching
                st.rerun()

            except RuntimeError as error:
                st.error(str(error))

else:
    # Validate the saved coaching response.
    required_fields = [
        "performance_summary",
        "topics_to_revise",
        "recommended_actions",
        "practice_questions",
        "preparation_priority",
        "motivational_feedback",
    ]

    missing_fields = [
        field for field in required_fields
        if field not in coaching
    ]

    if missing_fields:
        st.error(f"Missing coaching fields: {missing_fields}")
    else:
        st.success("Personalized coaching generated.")

        st.markdown("### Performance Summary")
        st.write(coaching["performance_summary"])

        st.markdown("### Topics to Revise")
        for topic in coaching["topics_to_revise"]:
            st.write(f"📚 {topic}")

        st.markdown("### Recommended Actions")
        for action in coaching["recommended_actions"]:
            st.write(f"✅ {action}")

        st.markdown("### Practice Questions")
        for index, question in enumerate(
            coaching["practice_questions"], start=1
        ):
            st.write(f"{index}. {question}")

        st.markdown("### Preparation Priority")
        st.warning(coaching["preparation_priority"])

        st.markdown("### Motivational Feedback")
        st.info(coaching["motivational_feedback"])


st.divider()

if st.button("Return to Live Interview"):
    st.switch_page("pages/2_Live_Interview.py")
