"""
FastAPI Server for AI Social Media Agent
RESTful API for workflow management
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime
import uvicorn
import os

# --- FIX: Added 'src.' prefix to imports ---
from src.workflows.post_workflow import SocialMediaWorkflow
from src.integrations.mastodon_client import MastodonClient
from src.integrations.matrix_client import MatrixClient


# Pydantic models for API
class CreatePostRequest(BaseModel):
    topic: str
    platform: Literal["mastodon", "matrix", "both"] = "mastodon"


class ApprovalRequest(BaseModel):
    thread_id: str
    approved: bool
    feedback: Optional[str] = None
    scheduled_time: Optional[str] = None


class SetupMastodonRequest(BaseModel):
    instance_url: str
    username: str
    password: str


class SetupMatrixRequest(BaseModel):
    homeserver: str
    username: str
    password: str


# Initialize FastAPI
app = FastAPI(
    title="AI Social Media Agent",
    description="Autonomous social media agent with human-in-the-loop approval",
    version="1.0.0"
)

# CORS for web interfaces
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize workflow
workflow = SocialMediaWorkflow()


@app.get("/")
async def root():
    """API health check"""
    return {
        "status": "online",
        "service": "AI Social Media Agent",
        "version": "1.0.0",
        "components": {
            "llm": "Ollama (Local)",
            "platforms": ["Mastodon", "Matrix"],
            "workflow": "LangGraph with HITL"
        }
    }


@app.post("/api/posts/create")
async def create_post(request: CreatePostRequest, background_tasks: BackgroundTasks):
    """
    Create a new social media post
    This starts the workflow and pauses at human approval
    """
    try:
        result = await workflow.start_workflow(
            topic=request.topic,
            platform=request.platform
        )
        
        return {
            "success": True,
            "message": "Post generated and awaiting approval",
            "data": result
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/posts/approve")
async def approve_post(request: ApprovalRequest):
    """
    Approve or reject a post (Human-in-the-Loop response)
    This continues the workflow from the checkpoint
    """
    try:
        result = await workflow.approve_post(
            thread_id=request.thread_id,
            approved=request.approved,
            feedback=request.feedback,
            scheduled_time=request.scheduled_time
        )
        
        return {
            "success": True,
            "message": "Workflow continued",
            "data": result
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/posts/{thread_id}")
async def get_post_status(thread_id: str):
    """Get current status of a post workflow"""
    # Note: MemorySaver doesn't support easy querying of history by ID 
    # without running the graph, so we return a placeholder or 
    # you would need to implement a lookup mechanism.
    return {
        "success": True, 
        "message": "Status lookup requires database persistence (SqliteSaver)",
        "thread_id": thread_id
    }


@app.post("/api/setup/mastodon")
async def setup_mastodon(request: SetupMastodonRequest):
    """
    One-time Mastodon setup
    Creates app registration and logs in
    """
    try:
        # Create app
        creds = MastodonClient.create_app(
            request.instance_url,
            app_name="AI Social Agent"
        )
        
        # Login
        access_token = MastodonClient.login(
            request.instance_url,
            creds["client_id"],
            creds["client_secret"],
            request.username,
            request.password
        )
        
        return {
            "success": True,
            "message": "Mastodon configured successfully",
            "data": {
                "instance_url": request.instance_url,
                "access_token": access_token
            },
            "instructions": "Save MASTODON_INSTANCE and MASTODON_ACCESS_TOKEN to .env"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    """
    Comprehensive health check
    """
    health = {
        "api": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {}
    }
    
    # Check Ollama
    try:
        from src.agents.content_generator import ContentGeneratorAgent
        agent = ContentGeneratorAgent()
        health["components"]["ollama"] = "connected"
    except:
        health["components"]["ollama"] = "disconnected"
    
    # Check Mastodon
    try:
        mastodon = MastodonClient()
        if mastodon.client:
            health["components"]["mastodon"] = "configured"
        else:
            health["components"]["mastodon"] = "not_configured"
    except:
        health["components"]["mastodon"] = "error"
    
    return health