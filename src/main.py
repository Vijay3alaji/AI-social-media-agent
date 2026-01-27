"""
FastAPI Server for AI Social Media Agent
Combines the Demo UI with your robust API endpoints.
"""

import os
import sys
from datetime import datetime
from typing import Optional, Literal

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

# --- 1. SETUP & IMPORTS ---

# Load environment variables
load_dotenv()

# Ensure we can import from local folders (fix for Render/Local paths)
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Imports (assuming folders are siblings to main.py)
try:
    from workflows.post_workflow import SocialMediaWorkflow
    from integrations.mastodon_client import MastodonClient
    from integrations.matrix_client import MatrixClient
except ImportError:
    # Fallback if using src. directory structure
    from src.workflows.post_workflow import SocialMediaWorkflow
    from src.integrations.mastodon_client import MastodonClient
    from src.integrations.matrix_client import MatrixClient


# --- 2. DATA MODELS ---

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


# --- 3. APP INITIALIZATION ---

app = FastAPI(
    title="AI Social Media Agent",
    description="Autonomous agent with Human-in-the-Loop approval",
    version="1.0.0"
)

# CORS (Crucial for the UI)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Workflow Logic
workflow = SocialMediaWorkflow()


# --- 4. ROUTES ---

# === UI ROUTE (NEW) ===
@app.get("/", response_class=FileResponse)
async def read_root():
    """
    Serves the Live Demo UI (index.html).
    This allows recruiters to interact with the agent directly.
    """
    file_path = "index.html"
    if not os.path.exists(file_path):
        return JSONResponse(
            status_code=404, 
            content={"error": "index.html not found. Please ensure it exists in the root directory."}
        )
    return FileResponse(file_path)


# === API ENDPOINTS ===

@app.post("/api/posts/create")
async def create_post(request: CreatePostRequest, background_tasks: BackgroundTasks):
    """
    Step 1: Start Workflow
    Generates content and pauses for approval.
    """
    try:
        print(f"🚀 Starting workflow: {request.topic} [{request.platform}]")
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
        print(f"❌ Error creating post: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/posts/approve")
async def approve_post(request: ApprovalRequest):
    """
    Step 2: Human Approval
    Resumes workflow from the paused state.
    """
    try:
        print(f"👤 Processing approval for thread: {request.thread_id}")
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
        print(f"❌ Error approving post: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/posts/{thread_id}")
async def get_post_status(thread_id: str):
    """
    Get Status
    Note: Since we use MemorySaver for the demo, historical lookup is limited.
    """
    return {
        "success": True, 
        "message": "Active workflow state found (MemorySaver)",
        "thread_id": thread_id,
        "note": "For persistent history, switch backend to SqliteSaver/Postgres"
    }


@app.post("/api/setup/mastodon")
async def setup_mastodon(request: SetupMastodonRequest):
    """One-time Mastodon configuration helper"""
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
    """System Health Check"""
    health = {
        "api": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "workflow": "active",
            "persistence": "memory (demo mode)"
        }
    }
    
    # Check Mastodon
    try:
        if workflow.mastodon and workflow.mastodon.client:
            health["components"]["mastodon"] = "connected"
        else:
            health["components"]["mastodon"] = "not_configured"
    except:
        health["components"]["mastodon"] = "error"

    # Check Generator (Groq)
    try:
        if workflow.generator:
            health["components"]["ai_engine"] = "connected (groq)"
    except:
        health["components"]["ai_engine"] = "error"
    
    return health


# --- 5. SERVER RUNNER ---

if __name__ == "__main__":
    print("✨ AI Social Agent Starting...")
    print(f"📂 UI serving enabled: {os.path.exists('index.html')}")
    uvicorn.run(app, host="0.0.0.0", port=8000)