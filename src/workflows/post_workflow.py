"""
LangGraph Workflow with Human-in-the-Loop
Stable Version: Uses MemorySaver for Render compatibility.
"""

import os
from datetime import datetime
from typing import Literal

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

# Ensure these imports match your folder structure
from workflows.state import PostState, create_initial_state
from agents.content_generator import ContentGeneratorAgent, ReviewerAgent
from integrations.mastodon_client import MastodonClient
from integrations.matrix_client import MatrixClient


class SocialMediaWorkflow:
    def __init__(self):
        print("🔧 Initializing SocialMediaWorkflow...")
        
        # 1. Initialize Agents
        print("   Loading AI agents (Groq)...")
        # Using the supported Llama 3.3 model
        self.generator = ContentGeneratorAgent(model="llama-3.3-70b-versatile")
        self.reviewer = ReviewerAgent(model="llama-3.3-70b-versatile")
        
        # 2. Initialize Integrations
        self.mastodon = MastodonClient()
        self.matrix = MatrixClient()
        
        # 3. Build Graph
        self.workflow = self._build_graph()
        
        # 4. Checkpointer (MemorySaver)
        # This is the most stable option for a demo. 
        # Note: If you restart the server, previous threads are lost.
        self.checkpointer = MemorySaver()
        
        # 5. Compile with Interrupts
        self.app = self.workflow.compile(
            checkpointer=self.checkpointer,
            interrupt_before=["human_approval"]
        )
        print("   ✅ Workflow initialized!")

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(PostState)
        
        graph.add_node("generate_content", self._generate_content_node)
        graph.add_node("ai_review", self._ai_review_node)
        graph.add_node("human_approval", self._human_approval_node)
        graph.add_node("publish_post", self._publish_post_node)
        
        graph.set_entry_point("generate_content")
        graph.add_edge("generate_content", "ai_review")
        graph.add_edge("ai_review", "human_approval")
        
        graph.add_conditional_edges(
            "human_approval",
            self._route_approval,
            {
                "approved": "publish_post",
                "rejected": END,
                "needs_revision": "generate_content"
            }
        )
        
        graph.add_edge("publish_post", END)
        return graph
    
    # --- NODES ---

    async def _generate_content_node(self, state: PostState) -> dict:
        print(f"🤖 GENERATING: {state['topic']}")
        
        if state["iterations"] >= 3:
            return {"approval_status": "rejected"}
        
        content = await self.generator.generate_content(state["topic"], state["platform"])
        
        variants = []
        if hasattr(self.generator, 'generate_variants'):
            try:
                variants = await self.generator.generate_variants(state["topic"], state["platform"], count=2)
            except: pass

        return {
            "generated_content": content,
            "content_variants": variants,
            "iterations": state["iterations"] + 1,
            "updated_at": datetime.now().isoformat()
        }
    
    async def _ai_review_node(self, state: PostState) -> dict:
        print("🔍 AI REVIEW RUNNING")
        review = await self.reviewer.review_content(state["generated_content"], state["platform"])
        
        if review["score"] < 5.0:
            return {
                "ai_review_score": review["score"],
                "ai_review_feedback": review["feedback"],
                "approval_status": "needs_revision"
            }
        
        return {
            "ai_review_score": review["score"],
            "ai_review_feedback": review["feedback"],
            "approval_status": "pending"
        }
    
    async def _human_approval_node(self, state: PostState) -> dict:
        """
        Pass-through node. It trusts the state set by approve_post.
        """
        status = state.get("approval_status")
        print(f"⏸️  HUMAN APPROVAL NODE (Current Status: {status})")
        # We return empty dict so we don't accidentally overwrite the 'approved' status
        return {} 
    
    async def _publish_post_node(self, state: PostState) -> dict:
        print("🚀 PUBLISHING POST...")
        results = {}
        
        if state["platform"] in ["mastodon", "both"]:
            if self.mastodon.client:
                res = self.mastodon.post_status(state["generated_content"])
                if res.get("id"):
                    results["mastodon_post_id"] = res.get("id")
                    print(f"   ✅ Posted to Mastodon: {res.get('id')}")
                else:
                    results["error_message"] = res.get("error")
                    print(f"   ❌ Mastodon Failed: {res.get('error')}")
            else:
                print("   ⚠️ No Mastodon credentials found (Skipping)")
                results["error_message"] = "No credentials"

        status = "posted" if not results.get("error_message") else "failed"
        return {
            "posting_status": status,
            "mastodon_post_id": results.get("mastodon_post_id"),
            "updated_at": datetime.now().isoformat()
        }
    
    def _route_approval(self, state: PostState) -> Literal["approved", "rejected", "needs_revision"]:
        status = state.get("approval_status")
        print(f"🔀 ROUTING DECISION: {status}")
        
        if status == "approved":
            return "approved"
        elif status == "rejected":
            return "rejected"
        else:
            return "needs_revision"

    # --- API METHODS ---

    async def start_workflow(self, topic: str, platform: str) -> dict:
        initial_state = create_initial_state(topic, platform)
        thread_id = initial_state["post_id"]
        config = {"configurable": {"thread_id": thread_id}}
        
        result = await self.app.ainvoke(initial_state, config)
        
        return {
            "thread_id": thread_id,
            "content": result["generated_content"],
            "review": {
                "score": result["ai_review_score"],
                "feedback": result["ai_review_feedback"]
            }
        }

    async def approve_post(
        self, 
        thread_id: str, 
        approved: bool, 
        feedback: str = None, 
        scheduled_time: str = None
    ) -> dict:
        print(f"👤 USER INPUT: {approved} (Thread: {thread_id})")
        config = {"configurable": {"thread_id": thread_id}}
        
        # Check if thread exists in Memory
        try:
            current_state = await self.app.aget_state(config)
            if not current_state.values:
                print("❌ ERROR: Thread not found (Server likely restarted)")
                return {"error": "Session expired. Please generate a new post."}
        except Exception as e:
             print(f"❌ Error accessing state: {e}")

        # 1. Define the status
        status = "approved" if approved else ("needs_revision" if feedback else "rejected")
        print(f"   📝 Force-updating state to: {status}")

        # 2. EXPLICITLY Update the State (The Fix)
        # This ensures the router sees 'approved' 100% of the time
        await self.app.aupdate_state(
            config,
            {
                "approval_status": status,
                "human_feedback": feedback,
                "scheduled_time": scheduled_time,
                "updated_at": datetime.now().isoformat()
            }
        )
        
        # 3. Resume the workflow (Input is None because we already updated state)
        result = await self.app.ainvoke(None, config)
        
        return {
            "posting_status": result.get("posting_status"),
            "mastodon_id": result.get("mastodon_post_id"),
            "error": result.get("error_message")
        }