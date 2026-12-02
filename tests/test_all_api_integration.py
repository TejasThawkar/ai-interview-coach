"""
End-to-end API integration test for AI Interview Coach.

Run with FastAPI and Ollama running:
    python tests/test_all_api_integration.py

Optional:
    $env:API_BASE_URL = "http://127.0.0.1:8000"
"""

import os
import sys
import requests

BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 600
S = requests.Session()
RESULTS = []


def check(name, fn):
    try:
        result = fn()
        RESULTS.append((name, True, ""))
        print(f"[PASS] {name}")
        return result
    except Exception as exc:
        RESULTS.append((name, False, str(exc)))
        print(f"[FAIL] {name}: {exc}")
        return None


def api(method, path, expected=200, **kwargs):
    response = S.request(
        method, BASE + path,
        timeout=kwargs.pop("timeout", TIMEOUT),
        **kwargs,
    )
    if response.status_code != expected:
        raise AssertionError(
            f"HTTP {response.status_code}, expected {expected}: "
            f"{response.text[:1200]}"
        )
    return response.json() if response.content else {}


def need(value, message):
    if value is None or value == "":
        raise AssertionError(message)
    return value


def find_key(data, keys):
    if isinstance(data, dict):
        for key in keys:
            if data.get(key) not in (None, ""):
                return data[key]
        for value in data.values():
            found = find_key(value, keys)
            if found not in (None, ""):
                return found
    elif isinstance(data, list):
        for item in data:
            found = find_key(item, keys)
            if found not in (None, ""):
                return found
    return None


def run_topics():
    data = api("GET", "/api/topics/domains")
    domains = need(data.get("domains"), "No domains returned.")
    print(f"       {len(domains)} domains")

    domain = "Java Backend Developer"
    encoded_domain = requests.utils.quote(domain, safe="")
    data = api("GET", f"/api/topics/{encoded_domain}")
    topics = need(data.get("topics"), f"No topics for {domain}.")
    print(f"       {len(topics)} topics")

    topic_id = need(topics[0].get("id"), "First topic has no id.")
    detail = api(
        "GET",
        f"/api/topics/{encoded_domain}/{requests.utils.quote(str(topic_id), safe='')}",
    )
    need(detail.get("topic"), "Topic detail is empty.")


def run_interviews():
    started = api(
        "POST", "/api/interviews/start",
        json={"domain": "Java Backend Developer", "experience": "Fresher"},
    )
    interview_id = need(started.get("interview_id"), "No interview_id returned.")
    need(started.get("question"), "No initial question returned.")

    answer = api(
        "POST", f"/api/interviews/{interview_id}/answer",
        json={
            "candidate_answer": (
                "Java is an object-oriented programming language. "
                "It supports encapsulation, inheritance, polymorphism, "
                "and abstraction. The JVM executes Java bytecode."
            )
        },
    )
    answer_id = find_key(answer, ("answer_id",))
    if not answer_id:
        history = api("GET", f"/api/interviews/{interview_id}/history")
        answer_id = find_key(history, ("answer_id",))
    need(
        answer_id,
        "Could not find answer_id in submit response or interview history. "
        "Inspect the service response shape.",
    )

    evaluation = api(
        "POST",
        f"/api/interviews/{interview_id}/answers/{answer_id}/evaluate",
    )
    need(evaluation.get("evaluation"), "Evaluation payload missing.")

    coaching = api(
        "POST",
        f"/api/interviews/{interview_id}/answers/{answer_id}/coach",
    )
    need(coaching.get("coaching"), "Coaching payload missing.")

    api("GET", f"/api/interviews/{interview_id}/history")
    api("GET", f"/api/interviews/{interview_id}/evaluation-summary")
    all_interviews = api("GET", "/api/interviews/")
    if not isinstance(all_interviews, (list, dict)):
        raise AssertionError("Unexpected all-interviews response.")

    resumed = api("POST", f"/api/interviews/{interview_id}/resume")
    if resumed.get("interview_id") != interview_id:
        raise AssertionError("Resume returned a different interview ID.")

    api("POST", f"/api/interviews/{interview_id}/complete")


def run_roadmaps():
    payload = {
        "domain": "Java Backend Developer",
        "target_role": "Java Backend Developer API Integration Test",
        "experience": "Fresher",
        "duration_weeks": 2,
        "weekly_hours": 5,
    }
    roadmap = api("POST", "/api/roadmaps/generate", json=payload)
    roadmap_id = need(roadmap.get("roadmap_id"), "No roadmap_id returned.")
    weeks = need(roadmap.get("weeks"), "No weekly plans returned.")
    if len(weeks) != payload["duration_weeks"]:
        raise AssertionError(
            f"Expected 2 weeks, received {len(weeks)}."
        )

    retrieved = api("GET", f"/api/roadmaps/{roadmap_id}")
    if retrieved.get("roadmap_id") != roadmap_id:
        raise AssertionError("Retrieved roadmap ID mismatch.")

    versions = api(
        "GET", "/api/roadmaps/versions",
        params={
            "domain": payload["domain"],
            "target_role": payload["target_role"],
        },
    )
    if not isinstance(versions, list):
        raise AssertionError("Versions response is not a list.")
    if not any(item.get("roadmap_id") == roadmap_id for item in versions):
        raise AssertionError("Generated roadmap missing from versions.")

    week_number = weeks[0]["week_number"]
    updated = api(
        "PATCH",
        f"/api/roadmaps/{roadmap_id}/weeks/{week_number}/status",
        json={"status": "in_progress"},
    )
    if updated.get("status") != "in_progress":
        raise AssertionError("Week status update was not confirmed.")

    refreshed = api("GET", f"/api/roadmaps/{roadmap_id}")
    saved_week = next(
        (w for w in refreshed["weeks"] if w["week_number"] == week_number),
        None,
    )
    if not saved_week or saved_week.get("status") != "in_progress":
        raise AssertionError("Week status was not persisted.")


def main():
    print("=" * 68)
    print("AI INTERVIEW COACH - API INTEGRATION TEST")
    print(f"Target API: {BASE}")
    print("=" * 68)

    if not check("Backend / OpenAPI availability", lambda: api("GET", "/openapi.json", timeout=15)):
        print("\nStart FastAPI: uvicorn api.main:app --reload --host 127.0.0.1 --port 8000")
        return 1

    groups = [
        ("Topic APIs", run_topics, [
            "GET /api/topics/domains",
            "GET /api/topics/{domain}",
            "GET /api/topics/{domain}/{topic_id}",
        ]),
        ("Interview APIs", run_interviews, [
            "POST /api/interviews/start",
            "POST /api/interviews/{id}/answer",
            "POST /api/interviews/{id}/answers/{answer_id}/evaluate",
            "POST /api/interviews/{id}/answers/{answer_id}/coach",
            "GET /api/interviews/{id}/history",
            "GET /api/interviews/{id}/evaluation-summary",
            "GET /api/interviews/",
            "POST /api/interviews/{id}/resume",
            "POST /api/interviews/{id}/complete",
        ]),
        ("Roadmap APIs", run_roadmaps, [
            "POST /api/roadmaps/generate",
            "GET /api/roadmaps/{roadmap_id}",
            "GET /api/roadmaps/versions",
            "PATCH /api/roadmaps/{id}/weeks/{week_number}/status",
            "GET roadmap again to verify persisted status",
        ]),
    ]

    for title, workflow, endpoint_names in groups:
        print(f"\n--- {title} ---")
        before = len(RESULTS)
        result = check(title + " workflow", lambda: (workflow(), True)[1])
        if result is not None:
            # Workflow completed: report each covered endpoint.
            for endpoint in endpoint_names:
                RESULTS.append((endpoint, True, ""))
                print(f"[PASS] {endpoint}")
        elif len(RESULTS) == before:
            RESULTS.append((title, False, "Workflow did not complete."))

    passed = sum(ok for _, ok, _ in RESULTS)
    failed = len(RESULTS) - passed
    print("\n" + "=" * 68)
    print(f"SUMMARY: {passed} passed | {failed} failed | {len(RESULTS)} total")
    for name, ok, detail in RESULTS:
        if not ok:
            print(f"[FAIL] {name}: {detail}")
    print("=" * 68)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
