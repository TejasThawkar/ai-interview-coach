
def test_start_interview(client):
    response = client.post(
        "/api/interviews/start",
        json={
            "experience": "2 years",
            "domain": "Java Backend Developer",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "started"
    assert data["interview_id"]
    assert data["question"] == "What is HashMap in Java?"


def test_submit_answer(client):
    start = client.post(
        "/api/interviews/start",
        json={
            "experience": "2 years",
            "domain": "Java Backend Developer",
        },
    )

    interview_id = start.json()["interview_id"]

    response = client.post(
        f"/api/interviews/{interview_id}/answer",
        json={
            "candidate_answer": "HashMap stores key-value pairs.",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["answer_id"]
    assert data["question"] == "What is HashMap in Java?"
    assert data["next_question"] == "How does ConcurrentHashMap work?"
    assert data["status"] == "in_progress"


def test_evaluate_answer(client):
    start = client.post(
        "/api/interviews/start",
        json={
            "experience": "2 years",
            "domain": "Java Backend Developer",
        },
    )

    interview_id = start.json()["interview_id"]

    answer = client.post(
        f"/api/interviews/{interview_id}/answer",
        json={
            "candidate_answer": "HashMap stores key-value pairs.",
        },
    )

    answer_id = answer.json()["answer_id"]

    response = client.post(
        f"/api/interviews/{interview_id}/answers/{answer_id}/evaluate"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["provider"] == "ollama"
    assert data["evaluation"]["score"] == 8


def test_generate_coaching(client):
    start = client.post(
        "/api/interviews/start",
        json={
            "experience": "2 years",
            "domain": "Java Backend Developer",
        },
    )

    interview_id = start.json()["interview_id"]

    answer = client.post(
        f"/api/interviews/{interview_id}/answer",
        json={
            "candidate_answer": "HashMap stores key-value pairs.",
        },
    )

    answer_id = answer.json()["answer_id"]

    client.post(
        f"/api/interviews/{interview_id}/answers/{answer_id}/evaluate"
    )

    response = client.post(
        f"/api/interviews/{interview_id}/answers/{answer_id}/coach"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["coaching"]["preparation_priority"] == "Medium"


def test_interview_history(client):
    start = client.post(
        "/api/interviews/start",
        json={
            "experience": "2 years",
            "domain": "Java Backend Developer",
        },
    )

    interview_id = start.json()["interview_id"]

    answer = client.post(
        f"/api/interviews/{interview_id}/answer",
        json={
            "candidate_answer": "HashMap stores key-value pairs.",
        },
    )

    answer_id = answer.json()["answer_id"]

    client.post(
        f"/api/interviews/{interview_id}/answers/{answer_id}/evaluate"
    )

    client.post(
        f"/api/interviews/{interview_id}/answers/{answer_id}/coach"
    )

    response = client.get(
        f"/api/interviews/{interview_id}/history"
    )

    assert response.status_code == 200

    history = response.json()

    assert history["status"] == "in_progress"
    assert len(history["answer_history"]) == 1

    saved_answer = history["answer_history"][0]

    assert saved_answer["answer_id"] == answer_id
    assert saved_answer["evaluation"]["score"] == 8
    assert saved_answer["coaching"]["preparation_priority"] == "Medium"


def test_complete_interview(client):
    start = client.post(
        "/api/interviews/start",
        json={
            "experience": "2 years",
            "domain": "Java Backend Developer",
        },
    )

    interview_id = start.json()["interview_id"]

    response = client.post(
        f"/api/interviews/{interview_id}/complete"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "completed"


def test_reject_answer_after_completion(client):
    start = client.post(
        "/api/interviews/start",
        json={
            "experience": "2 years",
            "domain": "Java Backend Developer",
        },
    )

    interview_id = start.json()["interview_id"]

    client.post(
        f"/api/interviews/{interview_id}/complete"
    )

    response = client.post(
        f"/api/interviews/{interview_id}/answer",
        json={
            "candidate_answer": "This answer should be rejected.",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Interview is not active."


def test_evaluate_and_coach_after_completion(client):
    start = client.post(
        "/api/interviews/start",
        json={
            "experience": "2 years",
            "domain": "Python Developer",
        },
    )

    interview_id = start.json()["interview_id"]

    answer = client.post(
        f"/api/interviews/{interview_id}/answer",
        json={
            "candidate_answer": "Python dicts use open addressing hash tables.",
        },
    )

    answer_id = answer.json()["answer_id"]

    complete = client.post(
        f"/api/interviews/{interview_id}/complete"
    )
    assert complete.status_code == 200

    eval_response = client.post(
        f"/api/interviews/{interview_id}/answers/{answer_id}/evaluate"
    )
    assert eval_response.status_code == 200
    assert eval_response.json()["evaluation"]["score"] == 8

    coach_response = client.post(
        f"/api/interviews/{interview_id}/answers/{answer_id}/coach"
    )
    assert coach_response.status_code == 200
    assert coach_response.json()["coaching"]["preparation_priority"] == "Medium"
