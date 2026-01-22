"""
LangGraph Workflow with Human-in-the-Loop
The core agentic workflow orchestration!
"""

from langgraph.graph import StateGraph, END
# Use MemorySaver for stability (Resets on restart)
from langgraph.checkpoint.memory import MemorySaver
from datetime import datetime
from typing import Literal
import os

from src.workflows.state import PostState
from src.agents.content_generator import ContentGeneratorAgent, ReviewerAgent
from src.integrations.mastodon_client import MastodonClient
from src.integrations.matrix_client import MatrixClient


class SocialMediaWorkflow:
    """
    Complete workflow for social media post generation and approval
    
    Flow:
    1. Generate content → 2. AI Review → 3. Human Approval (HITL) 
    → 4. Schedule → 5. Publish
    """
    
    def __init__(self):
        # Initialize agents
        self.generator = ContentGeneratorAgent(model="llama3.2")
        self.reviewer = ReviewerAgent(model="llama3.2")
        
        # Initialize integrations
        self.mastodon = MastodonClient()
        self.matrix = MatrixClient()
        
        # Build the graph
        self.workflow = self._build_graph()
        
        # Initialize Checkpointer (RAM)
        self.checkpointer = MemorySaver()
        
        # Compile the graph
        self.app = self.workflow.compile(
            checkpointer=self.checkpointer,
            interrupt_before=["human_approval"]
        )
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine"""
        graph = StateGraph(PostState)
        
        # Add nodes
        graph.add_node("generate_content", self._generate_content_node)
        graph.add_node("ai_review", self._ai_review_node)
        graph.add_node("human_approval", self._human_approval_node)
        graph.add_node("schedule_post", self._schedule_post_node)
        graph.add_node("publish_post", self._publish_post_node)
        
        # Define flow
        graph.set_entry_point("generate_content")
        graph.add_edge("generate_content", "ai_review")
        graph.add_edge("ai_review", "human_approval")
        
        graph.add_conditional_edges(
            "human_approval",
            self._route_approval,
            {
                "approved": "schedule_post",
                "rejected": END,
                "needs_revision": "generate_content"
            }
        )
        
        graph.add_edge("schedule_post", "publish_post")
        graph.add_edge("publish_post", END)
        
        return graph
    
    async def _generate_content_node(self, state: PostState) -> dict:
        print(f"🤖 Generating content for: {state['topic']}")
        
        if state["iterations"] >= 3:
            return {"error_message": "Max iterations reached", "approval_status": "rejected"}
        
        content = await self.generator.generate_content(state["topic"], state["platform"])
        variants = await self.generator.generate_variants(state["topic"], state["platform"], count=2)
        
        print(f"✅ Generated content ({len(content)} chars)")
        return {
            "generated_content": content,
            "content_variants": variants,
            "iterations": state["iterations"] + 1,
            "updated_at": datetime.now().isoformat()
        }
    
    async def _ai_review_node(self, state: PostState) -> dict:
        print("🔍 AI reviewing content...")
        review = await self.reviewer.review_content(state["generated_content"], state["platform"])
        print(f"📊 Review score: {review['score']}/10")
        
        approval_status = "needs_revision" if review["score"] < 5.0 else "pending"
        
        return {
            "ai_review_score": review["score"],
            "ai_review_feedback": review["feedback"],
            "approval_status": approval_status
        }
    
    async def _human_approval_node(self, state: PostState) -> dict:
        """
        Node 3: Request human approval (HITL CHECKPOINT!)
        """
        # --- CRITICAL FIX ---
        # If the status is ALREADY set (by the user via API), preserve it!
        # We return the EXISTING status to satisfy the "Must write to state" rule.
        if state.get("approval_status") in ["approved", "rejected"]:
            print(f"⏩ Human decision found: {state['approval_status']}")
            return {"approval_status": state["approval_status"]}
            
        print("⏸️  Requesting human approval...")
        
        approval_room = os.getenv("MATRIX_APPROVAL_ROOM")
        if approval_room and self.matrix.client:
            await self.matrix.send_approval_request(
                room_id=approval_room,
                post_content=state["generated_content"],
                thread_id=state["post_id"]
            )
        
        return {"approval_status": "pending", "updated_at": datetime.now().isoformat()}
    
    async def _schedule_post_node(self, state: PostState) -> dict:
        print(f"📅 Scheduling post for {state.get('scheduled_time', 'now')}")
        return {"posting_status": "scheduled", "updated_at": datetime.now().isoformat()}
    
    async def _publish_post_node(self, state: PostState) -> dict:
        print(f"📤 Publishing to {state['platform']}...")
        results = {}
        
        # Mastodon logic
        if state["platform"] in ["mastodon", "both"]:
            try:
                scheduled_time = None
                raw_time = state.get("scheduled_time")
                
                # ROBUST FIX: Only parse if it is a real string and not "null"
                if raw_time and raw_time not in ["null", None]:
                    try:
                        scheduled_time = datetime.fromisoformat(raw_time)
                    except ValueError:
                        print(f"⚠️ Invalid time format: {raw_time}, posting immediately.")
                        scheduled_time = None
                
                mastodon_result = await self.mastodon.post_status(
                    content=state["generated_content"],
                    scheduled_at=scheduled_time
                )
                
                # Handle case where result might be None (if mock/error)
                if mastodon_result:
                    results["mastodon_post_id"] = str(mastodon_result.get("id"))
                    print(f"✅ Posted to Mastodon: {mastodon_result.get('url')}")
                else:
                    print("⚠️ Mastodon returned no result (Check credentials)")
                    
            except Exception as e:
                print(f"❌ Mastodon Error: {e}")
                results["error_message"] = f"Mastodon error: {str(e)}"

        results["posting_status"] = "posted"
        results["updated_at"] = datetime.now().isoformat()
        return results
    
    def _route_approval(self, state: PostState) -> Literal["approved", "rejected", "needs_revision"]:
        status = state["approval_status"]
        if status == "approved": return "approved"
        elif status == "rejected": return "rejected"
        else: return "needs_revision"
    
    async def start_workflow(self, topic: str, platform: str = "mastodon") -> dict:
        from src.workflows.state import create_initial_state
        initial_state = create_initial_state(topic, platform)
        thread_id = initial_state["post_id"]
        config = {"configurable": {"thread_id": thread_id}}
        
        result = await self.app.ainvoke(initial_state, config)
        
        return {
            "thread_id": thread_id,
            "status": result["approval_status"],
            "content": result["generated_content"],
            # --- FIX: Added the missing review data ---
            "review": {
                "score": result["ai_review_score"],
                "feedback": result["ai_review_feedback"]
            }
        }
    
    async def approve_post(self, thread_id: str, approved: bool, feedback: str = None, scheduled_time: str = None) -> dict:
        """Handles the human response and resumes the graph"""
        config = {"configurable": {"thread_id": thread_id}}
        
        if approved: approval_status = "approved"
        elif feedback: approval_status = "needs_revision"
        else: approval_status = "rejected"
        
        update = {
            "approval_status": approval_status,
            "human_feedback": feedback,
            "scheduled_time": scheduled_time,
            "updated_at": datetime.now().isoformat()
        }
        
        # 1. Update the state with your decision
        await self.app.aupdate_state(config, update)
        
        # 2. RESUME execution!
        # We pass None (input) because the state is already updated in the step above
        result = await self.app.ainvoke(None, config)
        
        return {
            "thread_id": thread_id,
            "status": result["posting_status"],
            "mastodon_id": result.get("mastodon_post_id")
        }
    
    async def get_workflow_state(self, thread_id: str) -> PostState:
        config = {"configurable": {"thread_id": thread_id}}
        state = await self.app.aget_state(config)
        return state.values