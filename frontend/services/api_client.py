
import requests

from config import API_BASE_URL


def start_interview(domain: str, experience: str):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/interviews/start",
            json={
                "domain": domain,
                "experience": experience,
            },
            timeout=300,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to start interview: {error}"
        ) from error


def submit_answer(interview_id: str, candidate_answer: str):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/interviews/{interview_id}/answer",
            json={
                "candidate_answer": candidate_answer,
            },
            timeout=300,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to submit answer: {error}"
        ) from error


def evaluate_answer(interview_id: str, answer_id: str):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/interviews/{interview_id}/answers/{answer_id}/evaluate",
            timeout=300,
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to evaluate answer: {error}"
        ) from error


def generate_coaching(interview_id: str, answer_id: str):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/interviews/{interview_id}/answers/{answer_id}/coach",
            timeout=600,
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to generate coaching: {error}"
        ) from error


def complete_interview(interview_id: str):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/interviews/{interview_id}/complete",
            timeout=60,
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to complete interview: {error}"
        ) from error



def get_interview_history(interview_id: str):
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/interviews/{interview_id}/history",
            timeout=30,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to retrieve interview history: {error}"
        ) from error


def get_all_interviews():
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/interviews/",
            timeout=30,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to retrieve interviews: {error}"
        ) from error


def resume_interview(interview_id: str):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/interviews/{interview_id}/resume",
            timeout=30,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to resume interview: {error}"
        ) from error



def get_interview_evaluation_summary(interview_id: str):
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/interviews/{interview_id}/evaluation-summary",
            timeout=30,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to retrieve evaluation summary: {error}"
        ) from error



def generate_roadmap(
    domain: str,
    target_role: str,
    experience: str,
    duration_weeks: int,
    weekly_hours: int,
):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/roadmaps/generate",
            json={
                "domain": domain,
                "target_role": target_role,
                "experience": experience,
                "duration_weeks": duration_weeks,
                "weekly_hours": weekly_hours,
            },
            timeout=600,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to generate roadmap: {error}"
        ) from error


def get_roadmap(roadmap_id: str):
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/roadmaps/{roadmap_id}",
            timeout=30,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to retrieve roadmap: {error}"
        ) from error


def get_roadmap_versions(domain: str, target_role: str):
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/roadmaps/versions",
            params={
                "domain": domain,
                "target_role": target_role,
            },
            timeout=30,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to retrieve roadmap versions: {error}"
        ) from error


def update_week_status(
    roadmap_id: str,
    week_number: int,
    status: str,
):
    try:
        response = requests.patch(
            f"{API_BASE_URL}/api/roadmaps/{roadmap_id}/weeks/{week_number}/status",
            json={
                "status": status,
            },
            timeout=30,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to update week status: {error}"
        ) from error


def get_learning_progress(
    roadmap_id: str,
    week_id: str,
    topic_id: str,
):
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/learning/progress",
            params={
                "roadmap_id": roadmap_id,
                "week_id": week_id,
                "topic_id": topic_id,
            },
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to retrieve learning progress: {error}"
        ) from error


def start_learning_session(
    roadmap_id: str,
    week_id: str,
    topic_id: str,
    topic_name: str,
):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/learning/sessions",
            json={
                "roadmap_id": roadmap_id,
                "week_id": week_id,
                "topic_id": topic_id,
                "topic_name": topic_name,
            },
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to start learning session: {error}"
        ) from error


def generate_learning_lessons(session_id: str):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/learning/sessions/{session_id}/generate",
            timeout=600,
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to generate learning lessons: {error}"
        ) from error


def get_learning_session(session_id: str):
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/learning/sessions/{session_id}",
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to retrieve learning session: {error}"
        ) from error


def submit_learning_answer(
    session_id: str,
    lesson_id: str,
    question_index: int,
    learner_answer: str,
):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/learning/sessions/{session_id}/lessons/{lesson_id}/answers",
            json={
                "question_index": question_index,
                "learner_answer": learner_answer,
            },
            timeout=600,
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to submit learning answer: {error}"
        ) from error


def update_learning_lesson_status(
    lesson_id: str,
    status: str,
):
    try:
        response = requests.patch(
            f"{API_BASE_URL}/api/learning/lessons/{lesson_id}/status",
            json={
                "status": status,
            },
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to update lesson status: {error}"
        ) from error


def complete_learning_session(session_id: str):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/learning/sessions/{session_id}/complete",
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to complete learning session: {error}"
        ) from error



def upload_knowledge_base_document(uploaded_file):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/knowledge-base/upload",
            files={
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type or "application/octet-stream",
                )
            },
            timeout=300,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to upload document: {error}"
        ) from error


def get_knowledge_base_documents():
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/knowledge-base/documents",
            timeout=30,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to retrieve Knowledge Base documents: {error}"
        ) from error


def delete_knowledge_base_document(filename: str):
    from urllib.parse import quote

    try:
        safe_filename = quote(filename, safe="")

        response = requests.delete(
            f"{API_BASE_URL}/api/knowledge-base/documents/{safe_filename}",
            timeout=30,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to delete Knowledge Base document: {error}"
        ) from error


def ask_knowledge_base(question: str, top_k: int = 3):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/knowledge-base/ask",
            json={
                "question": question,
                "top_k": top_k,
            },
            timeout=300,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to query Knowledge Base: {error}"
        ) from error
