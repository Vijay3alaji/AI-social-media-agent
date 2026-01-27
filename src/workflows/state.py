from typing import TypedDict, List, Optional
import uuid
from datetime import datetime

class PostState(TypedDict):
    # Workflow Inputs
    topic: str
    platform: str
    
    # Workflow State
    post_id: str
    iterations: int
    generated_content: str
    content_variants: List[str]
    
    # Review State
    ai_review_score: float
    ai_review_feedback: str
    
    # Approval State
    approval_status: str  # pending, approved, rejected, needs_revision
    human_feedback: Optional[str]
    
    # Posting State
    scheduled_time: Optional[str]
    posting_status: str   # pending, scheduled, posted, failed
    
    # Metadata
    created_at: str
    updated_at: str

def create_initial_state(topic: str, platform: str) -> PostState:
    return {
        "topic": topic,
        "platform": platform,
        "post_id": str(uuid.uuid4()),
        "iterations": 0,
        "generated_content": "",
        "content_variants": [],
        "ai_review_score": 0.0,
        "ai_review_feedback": "",
        "approval_status": "pending",
        "human_feedback": None,
        "scheduled_time": None,
        "posting_status": "pending",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }