
import streamlit as st

from config import DOMAINS, EXPERIENCE_LEVELS
from services.api_client import (
    generate_roadmap,
    get_roadmap,
    get_roadmap_versions,
    update_week_status,
)


st.set_page_config(
    page_title="Preparation Roadmap",
    page_icon="🗺️",
    layout="wide",
)

st.title("🗺️ AI Preparation Roadmap")

st.write(
    "Generate a personalized, week-by-week preparation plan "
    "based on your target role and available study time."
)

st.divider()


# Initialize session state
if "roadmap_data" not in st.session_state:
    st.session_state.roadmap_data = None


# --------------------------------------------------
# ROADMAP CONFIGURATION
# --------------------------------------------------

with st.container(border=True):

    st.subheader("Roadmap Configuration")

    col1, col2 = st.columns(2)

    with col1:
        domain = st.selectbox(
            "Developer Domain",
            DOMAINS,
            key="roadmap_domain",
        )

        experience = st.selectbox(
            "Experience Level",
            EXPERIENCE_LEVELS,
            key="roadmap_experience",
        )

        target_role = st.text_input(
            "Target Job Role",
            placeholder="e.g. Java Backend Developer",
            key="roadmap_target_role",
        )

    with col2:
        duration_weeks = st.number_input(
            "Preparation Duration (weeks)",
            min_value=1,
            max_value=52,
            value=4,
            step=1,
        )

        weekly_hours = st.number_input(
            "Available Study Hours per Week",
            min_value=1,
            max_value=80,
            value=10,
            step=1,
        )

    if st.button(
        "Generate Preparation Roadmap 🚀",
        type="primary",
        use_container_width=True,
    ):

        if not target_role.strip():
            st.warning("Please enter your target job role.")

        else:
            with st.spinner(
                "AI Planner is generating your preparation roadmap..."
            ):
                try:
                    result = generate_roadmap(
                        domain=domain,
                        target_role=target_role.strip(),
                        experience=experience,
                        duration_weeks=int(duration_weeks),
                        weekly_hours=int(weekly_hours),
                    )

                    st.session_state.roadmap_data = result
                    st.success("Preparation roadmap generated successfully!")

                except RuntimeError as error:
                    st.error(str(error))


# --------------------------------------------------
# DISPLAY ROADMAP
# --------------------------------------------------

roadmap = st.session_state.roadmap_data

if roadmap:

    st.divider()
    st.header("Your Preparation Plan")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Duration", f"{roadmap['duration_weeks']} weeks")
    col2.metric("Weekly Hours", roadmap["weekly_hours"])
    col3.metric("Version", roadmap["version"])
    col4.metric("Total Weeks", len(roadmap["weeks"]))

    st.write(
        f"**Target Role:** {roadmap['target_role']}  \n"
        f"**Domain:** {roadmap['domain']}  \n"
        f"**Experience:** {roadmap['experience']}"
    )

    st.divider()

    for week in roadmap["weeks"]:

        week_number = week["week_number"]

        with st.expander(
            f"Week {week_number}: {week['title']} "
            f"({week['status'].replace('_', ' ').title()})",
            expanded=(week_number == 1),
        ):

            st.markdown("**Weekly Goal**")
            st.write(week["goal"])

            st.markdown("**Topics to Cover**")
            for topic in week["topics"]:
                st.markdown(f"- {topic}")

            st.markdown("**Learning Activities**")
            for activity in week["learning_activities"]:
                st.markdown(f"- {activity}")

            st.markdown("**Practice Tasks**")
            for task in week["practice_tasks"]:
                st.markdown(f"- {task}")

            st.markdown("**Weekly Checkpoint**")
            st.info(week["checkpoint"])

            st.divider()

            status_options = [
                "not_started",
                "in_progress",
                "completed",
            ]

            selected_status = st.selectbox(
                "Update Progress",
                status_options,
                index=status_options.index(week["status"]),
                format_func=lambda value: value.replace("_", " ").title(),
                key=f"week_status_{roadmap['roadmap_id']}_{week_number}",
            )

            if st.button(
                "Save Progress",
                key=f"save_week_{roadmap['roadmap_id']}_{week_number}",
            ):

                try:
                    update_week_status(
                        roadmap_id=roadmap["roadmap_id"],
                        week_number=week_number,
                        status=selected_status,
                    )

                    # Refresh roadmap from database
                    st.session_state.roadmap_data = get_roadmap(
                        roadmap["roadmap_id"]
                    )

                    st.success("Progress updated successfully!")
                    st.rerun()

                except RuntimeError as error:
                    st.error(str(error))


# --------------------------------------------------
# PREVIOUS ROADMAP VERSIONS
# --------------------------------------------------

st.divider()

with st.expander("View Previous Roadmap Versions"):

    if st.button("Load Roadmap Versions"):

        if not st.session_state.roadmap_target_role.strip():
            st.warning("Enter a target job role first.")

        else:
            try:
                versions = get_roadmap_versions(
                    domain=st.session_state.roadmap_domain,
                    target_role=st.session_state.roadmap_target_role.strip(),
                )

                st.session_state.roadmap_versions = versions

            except RuntimeError as error:
                st.error(str(error))

    versions = st.session_state.get("roadmap_versions", [])

    if versions:

        for version in versions:
            col1, col2, col3 = st.columns([2, 2, 1])

            with col1:
                st.write(
                    f"**Version {version['version']}**"
                )

            with col2:
                st.write(
                    f"Status: {version['status']}"
                )

            with col3:
                if st.button(
                    "Load",
                    key=f"load_roadmap_{version['roadmap_id']}",
                ):

                    try:
                        st.session_state.roadmap_data = get_roadmap(
                            version["roadmap_id"]
                        )
                        st.rerun()

                    except RuntimeError as error:
                        st.error(str(error))

    elif "roadmap_versions" in st.session_state:
        st.info("No previous roadmap versions found.")
