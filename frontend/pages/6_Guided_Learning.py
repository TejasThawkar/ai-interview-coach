
import streamlit as st

from services.api_client import (
    get_roadmap,
    get_roadmap_versions,
    get_learning_progress,
    start_learning_session,
    generate_learning_lessons,
    get_learning_session,
    submit_learning_answer,
    update_learning_lesson_status,
    complete_learning_session,
)


st.set_page_config(
    page_title="Guided Learning",
    page_icon="📚",
    layout="wide",
)

st.title("📚 AI Guided Learning")

st.write(
    "Learn technical concepts step by step with AI-generated lessons, "
    "practice questions, and personalized feedback."
)

st.divider()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "learning_roadmap": None,
    "learning_session": None,
    "selected_week_id": None,
    "selected_topic": None,
    "selected_topic_id": None,
    "selected_lesson_index": 0,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# ROADMAP SELECTION
# --------------------------------------------------

st.header("1. Select Your Preparation Roadmap")

default_roadmap_id = (
    (st.session_state.get("roadmap_data") or {}).get("roadmap_id", "")
)

roadmap_id = st.text_input(
    "Roadmap ID",
    value=default_roadmap_id,
    placeholder="Enter or paste a preparation roadmap ID...",
    help="Enter the ID of an existing preparation roadmap.",
    key="learning_roadmap_id",
)

if st.button("Load Roadmap", type="primary"):
    if not roadmap_id.strip():
        st.warning("Please enter a roadmap ID.")
    else:
        try:
            roadmap = get_roadmap(roadmap_id.strip())
            st.session_state.learning_roadmap = roadmap
            st.session_state.learning_session = None
            st.session_state.selected_week_id = None
            st.session_state.selected_topic = None
            st.session_state.selected_topic_id = None
            st.session_state.selected_lesson_index = 0

            st.success("Roadmap loaded successfully!")
            st.rerun()

        except RuntimeError as error:
            st.error(str(error))


# --------------------------------------------------
# DISPLAY LOADED ROADMAP
# --------------------------------------------------

roadmap = st.session_state.learning_roadmap

if roadmap:

    st.divider()
    st.subheader("Selected Roadmap")

    col1, col2, col3 = st.columns(3)

    col1.metric("Target Role", roadmap["target_role"])
    col2.metric("Duration", f"{roadmap['duration_weeks']} weeks")
    col3.metric("Version", roadmap["version"])

    st.write(f"**Domain:** {roadmap['domain']}")
    st.write(f"**Experience:** {roadmap['experience']}")

    st.success("Your preparation roadmap is ready.")


# --------------------------------------------------
# WEEK AND TOPIC SELECTION
# --------------------------------------------------

if roadmap:

    st.divider()
    st.header("2. Choose Your Learning Topic")

    weeks = roadmap["weeks"]

    week_options = {
        f"Week {week['week_number']}: {week['title']}": week
        for week in weeks
    }

    selected_week_label = st.selectbox(
        "Select Preparation Week",
        list(week_options.keys()),
        key="learning_week_selector",
    )

    selected_week = week_options[selected_week_label]

    st.info(selected_week["goal"])

    topics = selected_week["topics"]

    selected_topic = st.selectbox(
        "Select Topic to Learn",
        topics,
        key="learning_topic_selector",
    )

    st.session_state.selected_week_id = selected_week["week_id"]
    st.session_state.selected_topic = selected_topic

    st.write(f"**Selected Topic:** {selected_topic}")


    if st.button(
        "Start / Resume Learning Session",
        type="primary",
        use_container_width=True,
    ):
        import re

        topic_id = re.sub(
            r"[^a-z0-9]+",
            "-",
            selected_topic.casefold(),
        ).strip("-")

        try:
            with st.spinner("Loading your learning session..."):
                session = start_learning_session(
                    roadmap_id=roadmap["roadmap_id"],
                    week_id=selected_week["week_id"],
                    topic_id=topic_id,
                    topic_name=selected_topic,
                )

                # Fetch the complete session, including saved lessons.
                session_details = get_learning_session(
                    session["session_id"]
                )

            st.session_state.learning_session = session_details
            st.session_state.selected_topic_id = topic_id
            st.session_state.selected_lesson_index = 0

            if session_details.get("lessons"):
                st.success("Your existing learning progress has been restored!")
            else:
                st.success("Learning session created successfully!")

            st.rerun()

        except RuntimeError as error:
            st.error(str(error))



# --------------------------------------------------
# AI LESSON GENERATION
# --------------------------------------------------


learning_session = st.session_state.learning_session

if learning_session:

    st.divider()
    st.header("3. Generate Your Learning Content")

    st.write(
        f"**Topic:** {learning_session['topic_name']}"
    )

    if learning_session.get("lessons"):

        st.success(
            f"Your existing learning content is restored. "
            f"{len(learning_session['lessons'])} lessons found."
        )

        st.info(
            "Continue from where you left off. "
            "Your completed lessons and remaining lessons are available below."
        )

    else:

        st.write(
            "Your AI Tutor will create structured lessons, "
            "examples, key concepts, and practice questions."
        )

        if st.button(
            "Generate AI Lessons",
            type="primary",
            use_container_width=True,
        ):

            with st.spinner(
                "AI Tutor is preparing your lessons. This may take a few minutes..."
            ):
                try:
                    generate_learning_lessons(
                        learning_session["session_id"]
                    )

                    session_details = get_learning_session(
                        learning_session["session_id"]
                    )

                    st.session_state.learning_session = session_details
                    st.session_state.selected_lesson_index = 0

                    st.success(
                        f"Successfully generated "
                        f"{len(session_details['lessons'])} lessons!"
                    )

                    st.rerun()

                except RuntimeError as error:
                    st.error(str(error))



# --------------------------------------------------
# LESSON NAVIGATION AND CONTENT
# --------------------------------------------------

learning_session = st.session_state.learning_session

if learning_session and learning_session.get("lessons"):

    st.divider()
    st.header("4. Your Learning Workspace")

    lessons = learning_session["lessons"]

    total_lessons = len(lessons)
    completed_lessons = sum(
        1 for lesson in lessons
        if lesson["status"] == "completed"
    )

    progress = completed_lessons / total_lessons

    col1, col2 = st.columns(2)

    col1.metric("Total Lessons", total_lessons)
    col2.metric("Completed Lessons", completed_lessons)

    st.progress(progress)

    st.caption(
        f"{completed_lessons} of {total_lessons} lessons completed"
    )

    st.divider()

    # Lesson selector
    lesson_options = {
        f"Lesson {lesson['lesson_number']}: {lesson['title']}": index
        for index, lesson in enumerate(lessons)
    }

    selected_lesson_label = st.selectbox(
        "Select Lesson",
        list(lesson_options.keys()),
        key="learning_lesson_selector",
    )

    lesson_index = lesson_options[selected_lesson_label]

    st.session_state.selected_lesson_index = lesson_index

    lesson = lessons[lesson_index]

    st.subheader(lesson["title"])

    st.caption(
        f"Status: {lesson['status'].replace('_', ' ').title()}"
    )

    st.markdown("### Learning Objective")
    st.write(lesson["objective"])

    st.markdown("### Explanation")
    st.markdown(lesson["explanation"])

    st.markdown("### Key Concepts")

    for concept in lesson["key_concepts"]:
        st.markdown(f"- {concept}")

    st.markdown("### Examples")

    for index, example in enumerate(lesson["examples"], start=1):
        st.markdown(f"**Example {index}**")
        st.write(example)

    st.markdown("### Key Takeaways")

    for takeaway in lesson["key_takeaways"]:
        st.markdown(f"- {takeaway}")

    st.divider()

    # Lesson status management
    if lesson["status"] != "completed":

        if st.button(
            "Mark Lesson as Completed",
            use_container_width=True,
        ):

            try:
                update_learning_lesson_status(
                    lesson_id=lesson["lesson_id"],
                    status="completed",
                )

                refreshed_session = get_learning_session(
                    learning_session["session_id"]
                )

                st.session_state.learning_session = refreshed_session

                st.success("Lesson marked as completed!")
                st.rerun()

            except RuntimeError as error:
                st.error(str(error))


# --------------------------------------------------
# PRACTICE QUESTIONS AND AI ASSESSMENT
# --------------------------------------------------

learning_session = st.session_state.learning_session

if learning_session and learning_session.get("lessons"):

    st.divider()
    st.header("5. Practice and Assessment")

    lessons = learning_session["lessons"]
    lesson_index = st.session_state.selected_lesson_index
    lesson = lessons[lesson_index]

    practice_questions = lesson["practice_questions"]

    if practice_questions:

        st.subheader("Test Your Understanding")

        for question_index, practice in enumerate(practice_questions):

            st.markdown(
                f"### Question {question_index + 1}"
            )

            st.write(practice["question"])

            with st.expander("Need a hint?"):
                st.info(practice["hint"])

            answer_key = (
                f"answer_{learning_session['session_id']}_"
                f"{lesson['lesson_id']}_{question_index}"
            )

            learner_answer = st.text_area(
                "Your Answer",
                key=answer_key,
                height=130,
                placeholder="Write your technical answer here...",
            )

            if st.button(
                "Submit Answer for AI Evaluation",
                key=f"submit_{answer_key}",
                type="primary",
                use_container_width=True,
            ):

                if not learner_answer.strip():
                    st.warning("Please enter your answer first.")

                else:
                    with st.spinner(
                        "AI Tutor is evaluating your answer..."
                    ):
                        try:
                            submit_learning_answer(
                                session_id=learning_session["session_id"],
                                lesson_id=lesson["lesson_id"],
                                question_index=question_index,
                                learner_answer=learner_answer.strip(),
                            )

                            # Reload the session so the UI uses persisted attempts
                            # from the backend rather than temporary Streamlit state.
                            refreshed_session = get_learning_session(
                                learning_session["session_id"]
                            )
                            st.session_state.learning_session = refreshed_session

                            st.success("Assessment completed!")
                            st.rerun()

                        except RuntimeError as error:
                            st.error(str(error))

            # Render all persisted attempts for this practice question.
            question_attempts = [
                attempt
                for attempt in lesson.get("attempts", [])
                if attempt.get("question") == practice["question"]
            ]

            # The API returns attempts in a stable order. Sort by timestamp
            # when available so the attempt history is shown chronologically.
            question_attempts.sort(
                key=lambda attempt: attempt.get("created_at", "")
            )

            if question_attempts:
                st.markdown(
                    f"**Assessment History: {len(question_attempts)} "
                    f"attempt{'s' if len(question_attempts) != 1 else ''}**"
                )

                for attempt_number, assessment in enumerate(
                    question_attempts,
                    start=1,
                ):
                    is_latest = attempt_number == len(question_attempts)
                    created_at = assessment.get("created_at")

                    expander_title = (
                        f"Attempt {attempt_number} · "
                        f"Score: {assessment['score']}/10"
                    )
                    if is_latest:
                        expander_title += " · Latest"

                    with st.expander(
                        expander_title,
                        expanded=is_latest,
                    ):
                        if created_at:
                            st.caption(f"Submitted: {created_at}")

                        st.markdown("**Your Answer**")
                        st.write(assessment["learner_answer"])

                        st.markdown("**AI Feedback**")
                        st.write(assessment["feedback"])

                        st.markdown("**Strengths**")
                        for strength in assessment.get("strengths", []):
                            st.markdown(f"- {strength}")

                        st.markdown("**Areas to Improve**")
                        for area in assessment.get("improvement_areas", []):
                            st.markdown(f"- {area}")

                st.divider()

    else:
        st.info("No practice questions available for this lesson.")


# --------------------------------------------------
# LEARNING PROGRESS AND SESSION COMPLETION
# --------------------------------------------------

learning_session = st.session_state.learning_session

if learning_session:

    st.divider()
    st.header("6. Learning Progress")

    lessons = learning_session.get("lessons", [])

    if lessons:

        completed_lessons = sum(
            1 for lesson in lessons
            if lesson["status"] == "completed"
        )

        total_lessons = len(lessons)

        progress = completed_lessons / total_lessons

        st.progress(progress)

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Lessons", total_lessons)
        col2.metric("Completed", completed_lessons)
        col3.metric(
            "Remaining",
            total_lessons - completed_lessons,
        )

        try:
            topic_progress = get_learning_progress(
                roadmap_id=learning_session["roadmap_id"],
                week_id=learning_session["week_id"],
                topic_id=learning_session["topic_id"],
            )

            st.markdown("### Topic Progress")

            st.write(
                f"**Status:** "
                f"{topic_progress['status'].replace('_', ' ').title()}"
            )

            st.write(
                f"**Latest Assessment Score:** "
                f"{topic_progress['latest_score']}/10"
                if topic_progress["latest_score"] is not None
                else "**Latest Assessment Score:** Not available"
            )

        except RuntimeError as error:
            st.warning(f"Unable to retrieve topic progress: {error}")

        st.divider()

        if completed_lessons == total_lessons:

            st.success(
                "Congratulations! You have completed all lessons."
            )

            if learning_session["status"] != "completed":

                if st.button(
                    "Complete Learning Session",
                    type="primary",
                    use_container_width=True,
                ):

                    try:
                        complete_learning_session(
                            learning_session["session_id"]
                        )

                        st.session_state.learning_session = (
                            get_learning_session(
                                learning_session["session_id"]
                            )
                        )

                        st.success("Learning session completed!")
                        st.rerun()

                    except RuntimeError as error:
                        st.error(str(error))

            else:
                st.success("This learning session is completed.")

        else:

            st.info(
                "Complete all lessons to finish this learning session."
            )
