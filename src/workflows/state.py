"""
Workflow State Definitions for Social Media Agent
Uses LangGraph's state management
"""

from typing import TypedDict, Literal, Annotated, Optional
from datetime import datetime
import operator


class PostState(TypedDict):
    """
    Complete state for social media post workflow
    This state is passed between all nodes in the graph
    """
    # Input
    topic: str
    platform: Literal["mastodon", "matrix", "both"]
    
    # Generated content
    generated_content: str
    content_variants: list[str]  # Multiple variations for A/B testing
    
    # Review & approval
    ai_review_score: float  # 0-10
    ai_review_feedback: str
    approval_status: Literal["pending", "approved", "rejected", "needs_revision"]
    human_feedback: Optional[str]
    
    # Scheduling
    scheduled_time: Optional[str]  # ISO format datetime
    post_id: str
    
    # Metadata
    iterations: int  # Track revision loops
    created_at: str
    updated_at: str
    
    # Posting results
    mastodon_post_id: Optional[str]
    matrix_room_id: Optional[str]
    posting_status: Literal["not_posted", "scheduled", "posted", "failed"]
    error_message: Optional[str]


class AgentMessage(TypedDict):
    """Messages passed between agents"""
    role: Literal["system", "user", "assistant"]
    content: str
    timestamp: str


def create_initial_state(topic: str, platform: str = "mastodon") -> PostState:
    """Create initial state for a new post workflow"""
    now = datetime.now().isoformat()
    
    return PostState(
        topic=topic,
        platform=platform,
        generated_content="",
        content_variants=[],
        ai_review_score=0.0,
        ai_review_feedback="",
        approval_status="pending",
        human_feedback=None,
        scheduled_time=None,
        post_id=f"post_{datetime.now().timestamp()}",
        iterations=0,
        created_at=now,
        updated_at=now,
        mastodon_post_id=None,
        matrix_room_id=None,
        posting_status="not_posted",
        error_message=None
    )