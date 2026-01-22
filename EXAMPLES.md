# 🎯 Usage Examples

Practical examples showing how to use the AI Social Media Agent.

---

## Example 1: Basic Post Generation

### Python API

```python
import asyncio
from workflows.post_workflow import SocialMediaWorkflow

async def main():
    # Initialize workflow
    workflow = SocialMediaWorkflow()
    
    # Start workflow
    result = await workflow.start_workflow(
        topic="The future of decentralized AI",
        platform="mastodon"
    )
    
    print(f"Thread ID: {result['thread_id']}")
    print(f"Generated: {result['content']}")
    print(f"AI Score: {result['review']['score']}/10")
    
    # Approve the post
    await workflow.approve_post(
        thread_id=result['thread_id'],
        approved=True,
        scheduled_time="2024-01-24T14:00:00"
    )
    
    print("✅ Post scheduled!")

asyncio.run(main())
```

### REST API

```bash
# 1. Generate post
curl -X POST http://localhost:8000/api/posts/create \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "The future of decentralized AI",
    "platform": "mastodon"
  }'

# Response:
{
  "success": true,
  "data": {
    "thread_id": "post_1705924800",
    "content": "🤖 Decentralized AI is reshaping...",
    "status": "pending_approval"
  }
}

# 2. Approve post
curl -X POST http://localhost:8000/api/posts/approve \
  -H "Content-Type: application/json" \
  -d '{
    "thread_id": "post_1705924800",
    "approved": true,
    "scheduled_time": "2024-01-24T14:00:00"
  }'
```

---

## Example 2: Scheduled Daily Posts

```python
from scheduler import ContentScheduler
from apscheduler.triggers.cron import CronTrigger
import asyncio

async def main():
    scheduler = ContentScheduler()
    
    # Daily tech tip at 10 AM
    scheduler.scheduler.add_job(
        func=lambda: scheduler.workflow.start_workflow(
            topic="Daily tech productivity tip",
            platform="mastodon"
        ),
        trigger=CronTrigger(hour=10, minute=0),
        id='daily_tech_tip'
    )
    
    # Weekly roundup on Fridays
    scheduler.scheduler.add_job(
        func=lambda: scheduler.workflow.start_workflow(
            topic="This week in open source",
            platform="both"
        ),
        trigger=CronTrigger(day_of_week='fri', hour=16, minute=0),
        id='weekly_roundup'
    )
    
    scheduler.start()
    print("Scheduler running...")
    
    # Keep running
    while True:
        await asyncio.sleep(3600)

asyncio.run(main())
```

---

## Example 3: Content with Revisions

```python
async def generate_with_revisions():
    workflow = SocialMediaWorkflow()
    
    # First attempt
    result = await workflow.start_workflow(
        topic="Why open source matters",
        platform="mastodon"
    )
    
    thread_id = result['thread_id']
    
    # Request revision with specific feedback
    await workflow.approve_post(
        thread_id=thread_id,
        approved=False,
        feedback="Make it more engaging, add a question at the end"
    )
    
    # Check the revised version
    state = await workflow.get_workflow_state(thread_id)
    print(f"Revised content: {state['generated_content']}")
    
    # Approve revision
    await workflow.approve_post(
        thread_id=thread_id,
        approved=True
    )
```

---

## Example 4: Multi-Platform Posting

```python
async def post_to_all_platforms():
    """Post the same content to both Mastodon and Matrix"""
    
    workflow = SocialMediaWorkflow()
    
    result = await workflow.start_workflow(
        topic="Breaking: Major open source announcement",
        platform="both"  # Posts to Mastodon AND Matrix
    )
    
    # Auto-approve if AI score is high
    if result['review']['score'] >= 8.0:
        await workflow.approve_post(
            thread_id=result['thread_id'],
            approved=True
        )
        print("High quality content - auto-approved!")
    else:
        print("Awaiting manual review...")
```

---

## Example 5: Content Variants (A/B Testing)

```python
from agents.content_generator import ContentGeneratorAgent

async def generate_variants():
    """Generate multiple versions to pick the best"""
    
    agent = ContentGeneratorAgent()
    
    topic = "Tips for remote work productivity"
    
    # Generate 3 different versions
    variants = await agent.generate_variants(
        topic=topic,
        platform="mastodon",
        count=3
    )
    
    print("Generated variants:")
    for i, variant in enumerate(variants, 1):
        print(f"\nVariant {i}:")
        print(variant)
        print("-" * 50)
    
    # You could then:
    # 1. Show to human for selection
    # 2. A/B test them
    # 3. Use AI to pick best one
```

---

## Example 6: Custom Review Logic

```python
from workflows.post_workflow import SocialMediaWorkflow
from workflows.state import PostState

class CustomWorkflow(SocialMediaWorkflow):
    """Workflow with custom review rules"""
    
    async def _ai_review_node(self, state: PostState) -> dict:
        """Custom review with additional checks"""
        
        # Standard AI review
        review = await self.reviewer.review_content(
            state["generated_content"],
            state["platform"]
        )
        
        content = state["generated_content"]
        
        # Custom checks
        if len(content) > 450:  # Too long for Mastodon
            review["score"] -= 2
            review["feedback"] += " Content is too long."
        
        if "#sponsored" in content.lower():  # Flag sponsored
            review["feedback"] += " Contains sponsored content."
        
        # Require higher score for auto-approval
        if review["score"] < 7.0:
            review["recommendation"] = "needs_revision"
        
        return {
            "ai_review_score": review["score"],
            "ai_review_feedback": review["feedback"]
        }

# Use custom workflow
workflow = CustomWorkflow()
```

---

## Example 7: Matrix Integration for Approvals

```python
from integrations.matrix_client import MatrixClient
import asyncio

async def matrix_approval_flow():
    """Complete approval flow via Matrix"""
    
    # Initialize
    matrix = MatrixClient()
    workflow = SocialMediaWorkflow()
    
    # Generate post
    result = await workflow.start_workflow(
        topic="Latest AI developments",
        platform="mastodon"
    )
    
    # Send to Matrix for approval
    approval_room = "!your-approval-room:matrix.org"
    
    await matrix.send_approval_request(
        room_id=approval_room,
        post_content=result['content'],
        review_feedback=result['review']['feedback'],
        thread_id=result['thread_id']
    )
    
    print("✅ Approval request sent to Matrix!")
    print("React with ✅ to approve, ❌ to reject")
    
    # In practice, you'd have a webhook or polling
    # to detect Matrix reactions and continue the workflow

asyncio.run(matrix_approval_flow())
```

---

## Example 8: Batch Content Generation

```python
async def batch_generate():
    """Generate multiple posts at once"""
    
    workflow = SocialMediaWorkflow()
    
    topics = [
        "Benefits of pair programming",
        "Understanding async/await in Python",
        "Git best practices for teams",
        "Docker vs Kubernetes explained",
        "Mastering VS Code shortcuts"
    ]
    
    results = []
    
    for topic in topics:
        result = await workflow.start_workflow(
            topic=topic,
            platform="mastodon"
        )
        results.append(result)
        print(f"✅ Generated: {topic}")
    
    # Review all at once
    print(f"\n📊 Generated {len(results)} posts for review")
    
    for result in results:
        print(f"\nTopic: {result['content'][:50]}...")
        print(f"Score: {result['review']['score']}/10")
        
        # Auto-approve high-quality posts
        if result['review']['score'] >= 8.0:
            await workflow.approve_post(
                thread_id=result['thread_id'],
                approved=True
            )
            print("✅ Auto-approved")
        else:
            print("⏸️  Needs review")
```

---

## Example 9: Error Handling

```python
async def robust_posting():
    """Production-ready error handling"""
    
    workflow = SocialMediaWorkflow()
    
    try:
        result = await workflow.start_workflow(
            topic="Your topic here",
            platform="mastodon"
        )
        
        thread_id = result['thread_id']
        
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        return
    
    try:
        # Approve and post
        final = await workflow.approve_post(
            thread_id=thread_id,
            approved=True
        )
        
        if final['status'] == 'posted':
            print(f"✅ Successfully posted!")
            print(f"Mastodon ID: {final.get('mastodon_id')}")
        else:
            print(f"⚠️  Posted with warnings")
            
    except Exception as e:
        print(f"❌ Posting failed: {e}")
        
        # Could implement retry logic here
        print("Retrying in 5 minutes...")
```

---

## Example 10: Analytics Integration

```python
from datetime import datetime
import json

class AnalyticsWorkflow(SocialMediaWorkflow):
    """Workflow with analytics tracking"""
    
    def __init__(self):
        super().__init__()
        self.analytics_file = "data/analytics.jsonl"
    
    async def _publish_post_node(self, state: PostState) -> dict:
        """Publish and track analytics"""
        
        # Standard publishing
        result = await super()._publish_post_node(state)
        
        # Track analytics
        analytics = {
            "timestamp": datetime.now().isoformat(),
            "thread_id": state["post_id"],
            "topic": state["topic"],
            "platform": state["platform"],
            "ai_score": state["ai_review_score"],
            "iterations": state["iterations"],
            "mastodon_id": result.get("mastodon_post_id"),
            "content_length": len(state["generated_content"])
        }
        
        # Append to analytics file
        with open(self.analytics_file, "a") as f:
            f.write(json.dumps(analytics) + "\n")
        
        return result

# Use analytics workflow
workflow = AnalyticsWorkflow()
```

---

## Example 11: Testing Workflow Components

```python
import pytest
from workflows.post_workflow import SocialMediaWorkflow

@pytest.mark.asyncio
async def test_content_generation():
    """Test content generation"""
    workflow = SocialMediaWorkflow()
    
    result = await workflow.start_workflow(
        topic="Testing AI workflows",
        platform="mastodon"
    )
    
    assert result['status'] == 'pending_approval'
    assert len(result['content']) > 0
    assert result['review']['score'] >= 0
    assert result['review']['score'] <= 10

@pytest.mark.asyncio
async def test_approval_flow():
    """Test approval and posting"""
    workflow = SocialMediaWorkflow()
    
    # Generate
    result = await workflow.start_workflow(
        topic="Test post",
        platform="mastodon"
    )
    
    thread_id = result['thread_id']
    
    # Approve
    final = await workflow.approve_post(
        thread_id=thread_id,
        approved=True
    )
    
    # Note: Will fail if Mastodon not configured
    # but tests the workflow logic
```

---

## Example 12: Web Dashboard Integration

```python
from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
import json

app = FastAPI()

# Store active workflows
active_workflows = {}

@app.post("/dashboard/generate")
async def dashboard_generate(topic: str, platform: str):
    """Generate post via dashboard"""
    workflow = SocialMediaWorkflow()
    
    result = await workflow.start_workflow(topic, platform)
    
    # Store for real-time updates
    active_workflows[result['thread_id']] = result
    
    return result

@app.websocket("/ws/updates")
async def websocket_updates(websocket: WebSocket):
    """Real-time workflow updates"""
    await websocket.accept()
    
    while True:
        # Send updates about active workflows
        await websocket.send_json({
            "active_count": len(active_workflows),
            "workflows": list(active_workflows.values())
        })
        
        await asyncio.sleep(2)
```

---

## 🎓 Next Steps

After trying these examples:

1. **Customize prompts** for your brand voice
2. **Add error recovery** and retry logic
3. **Build analytics dashboard** to track performance
4. **Implement A/B testing** with variants
5. **Add more platforms** (Discord, Reddit, etc.)
6. **Create automated campaigns** with scheduler

---

For more examples, see:
- `/tests` directory for unit tests
- GitHub discussions for community examples
- Documentation at `/docs`