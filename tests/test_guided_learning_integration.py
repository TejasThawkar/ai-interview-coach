
import os
import sys
import requests

BASE = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

TIMEOUT = 600
S = requests.Session()


def api(method, path, expected=200, **kwargs):
    response = S.request(
        method,
        BASE + path,
        timeout=kwargs.pop("timeout", TIMEOUT),
        **kwargs,
    )

    if response.status_code != expected:
        raise AssertionError(
            f"HTTP {response.status_code}, expected {expected}: "
            f"{response.text[:1500]}"
        )

    return response.json() if response.content else {}


def need(value, message):
    if value is None or value == "":
        raise AssertionError(message)
    return value


def run_guided_learning():
    print("\n--- Guided Learning Integration Test ---")

    # 1. Generate a new roadmap
    roadmap = api(
        "POST",
        "/api/roadmaps/generate",
        json={
            "domain": "Java Backend Developer",
            "target_role": "Java Backend Developer Guided Learning Test",
            "experience": "Fresher",
            "duration_weeks": 2,
            "weekly_hours": 5,
        },
    )

    roadmap_id = need(
        roadmap.get("roadmap_id"),
        "Roadmap ID missing.",
    )

    weeks = need(
        roadmap.get("weeks"),
        "Roadmap weeks missing.",
    )

    week = weeks[0]

    week_id = need(
        week.get("week_id"),
        "Week ID missing.",
    )

    topics = need(
        week.get("topics"),
        "No topics found in the first week.",
    )

    topic_name = topics[0]

    print("[PASS] Preparation roadmap generated")

    # 2. Create learning session
    session = api(
        "POST",
        "/api/learning/sessions",
        json={
            "roadmap_id": roadmap_id,
            "week_id": week_id,
            "topic_id": "guided-learning-integration-test",
            "topic_name": topic_name,
        },
    )

    session_id = need(
        session.get("session_id"),
        "Learning session ID missing.",
    )

    print("[PASS] Learning session created")

    # 3. Generate lessons
    generated = api(
        "POST",
        f"/api/learning/sessions/{session_id}/generate",
    )

    lessons_generated = generated.get("lessons_generated", 0)

    if lessons_generated < 1:
        raise AssertionError("No lessons generated.")

    lessons = need(
        generated.get("lessons"),
        "Generated lessons missing.",
    )

    first_lesson = lessons[0]

    lesson_id = need(
        first_lesson.get("lesson_id"),
        "Lesson ID missing.",
    )

    print(
        f"[PASS] Tutor generated {lessons_generated} lessons"
    )

    # 4. Retrieve session and verify hidden answers
    retrieved = api(
        "GET",
        f"/api/learning/sessions/{session_id}",
    )

    saved_lessons = need(
        retrieved.get("lessons"),
        "Saved lessons missing.",
    )

    if len(saved_lessons) != lessons_generated:
        raise AssertionError("Lesson persistence count mismatch.")

    for lesson in saved_lessons:
        for question in lesson.get("practice_questions", []):
            if "expected_answer" in question:
                raise AssertionError(
                    "Expected answer exposed in API response."
                )

    print("[PASS] Lessons persisted and expected answers hidden")

    # 5. Submit a practice answer
    answer = api(
        "POST",
        f"/api/learning/sessions/{session_id}"
        f"/lessons/{lesson_id}/answers",
        json={
            "question_index": 0,
            "learner_answer": (
                "The Java Collections Framework provides "
                "standard interfaces and classes to store, "
                "retrieve, and manipulate groups of objects."
            ),
        },
    )

    need(
        answer.get("attempt_id"),
        "Assessment attempt ID missing.",
    )

    score = answer.get("score")

    if not isinstance(score, int) or not 0 <= score <= 10:
        raise AssertionError("Invalid assessment score.")

    need(answer.get("feedback"), "Assessment feedback missing.")

    print(f"[PASS] Tutor assessment completed: {score}/10")

    # 6. Complete first lesson
    updated = api(
        "PATCH",
        f"/api/learning/lessons/{lesson_id}/status",
        json={"status": "completed"},
    )

    if updated.get("status") != "completed":
        raise AssertionError("Lesson completion failed.")

    print("[PASS] Lesson status updated")

    # 7. Verify topic progress
    progress = api(
        "GET",
        "/api/learning/progress",
        params={
            "roadmap_id": roadmap_id,
            "week_id": week_id,
            "topic_id": "guided-learning-integration-test",
        },
    )

    if progress.get("lessons_completed") != 1:
        raise AssertionError("Completed lesson count mismatch.")

    if progress.get("total_lessons") != lessons_generated:
        raise AssertionError("Total lesson count mismatch.")

    if progress.get("latest_score") != score:
        raise AssertionError("Latest assessment score mismatch.")

    print("[PASS] Topic progress persisted")

    # 8. Complete remaining lessons
    for lesson in saved_lessons[1:]:
        api(
            "PATCH",
            f"/api/learning/lessons/{lesson['lesson_id']}/status",
            json={"status": "completed"},
        )

    final_progress = api(
        "GET",
        "/api/learning/progress",
        params={
            "roadmap_id": roadmap_id,
            "week_id": week_id,
            "topic_id": "guided-learning-integration-test",
        },
    )

    if final_progress.get("status") != "completed":
        raise AssertionError("Topic was not marked completed.")

    if final_progress.get("lessons_completed") != lessons_generated:
        raise AssertionError("Not all lessons are completed.")

    print("[PASS] All lessons completed")

    # 9. Complete learning session
    completed = api(
        "POST",
        f"/api/learning/sessions/{session_id}/complete",
    )

    if completed.get("status") != "completed":
        raise AssertionError("Learning session completion failed.")

    print("[PASS] Learning session completed")

    print("\nGUIDED LEARNING TEST PASSED")
    print(f"Roadmap ID: {roadmap_id}")
    print(f"Session ID: {session_id}")
    print(f"Lessons generated: {lessons_generated}")
    print(f"Assessment score: {score}/10")


def main():
    print("=" * 60)
    print("GUIDED LEARNING API INTEGRATION TEST")
    print(f"Target API: {BASE}")
    print("=" * 60)

    try:
        api("GET", "/openapi.json", timeout=15)
        run_guided_learning()
        return 0

    except Exception as error:
        print(f"\n[FAIL] {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
