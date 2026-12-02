
from fastapi import APIRouter, HTTPException

from api.data.topic_catalogue import (
    get_available_domains,
    get_topics_by_domain,
    get_topic_by_id,
)

router = APIRouter(
    prefix="/api/topics",
    tags=["Topics"],
)


@router.get("/domains")
async def get_domains():
    """Retrieve all supported interview domains."""
    return {
        "domains": get_available_domains()
    }


@router.get("/{domain}")
async def get_domain_topics(domain: str):
    """Retrieve all topics for a selected domain."""

    topics = get_topics_by_domain(domain)

    if not topics:
        raise HTTPException(
            status_code=404,
            detail=f"No topics found for domain: {domain}",
        )

    return {
        "domain": domain,
        "total_topics": len(topics),
        "topics": topics,
    }


@router.get("/{domain}/{topic_id}")
async def get_domain_topic(domain: str, topic_id: str):
    """Retrieve a specific topic."""

    topic = get_topic_by_id(domain, topic_id)

    if topic is None:
        raise HTTPException(
            status_code=404,
            detail="Topic not found.",
        )

    return {
        "domain": domain,
        "topic": topic,
    }
