
from api.data.topic_catalogue import (
    get_available_domains,
    get_topics_by_domain,
    get_topic_by_id,
)


def test_all_four_domains_are_available():
    domains = get_available_domains()

    assert len(domains) == 4
    assert "Java Backend Developer" in domains
    assert "GenAI / AI Engineer" in domains
    assert "Python Developer" in domains
    assert "Full Stack Developer" in domains


def test_java_backend_topics_are_available():
    topics = get_topics_by_domain("Java Backend Developer")

    assert len(topics) == 7
    assert any(topic["id"] == "java-core" for topic in topics)


def test_get_topic_by_id():
    topic = get_topic_by_id(
        "Java Backend Developer",
        "java-core",
    )

    assert topic is not None
    assert topic["name"] == "Core Java"
    assert "Collections Framework" in topic["subtopics"]


def test_invalid_domain_returns_empty_list():
    assert get_topics_by_domain("Invalid Domain") == []


def test_invalid_topic_returns_none():
    assert get_topic_by_id(
        "Java Backend Developer",
        "invalid-topic",
    ) is None
