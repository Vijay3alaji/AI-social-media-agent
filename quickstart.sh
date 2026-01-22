# AI Social Media Agent - Complete Setup Guide

## 🎯 What You'll Build

An autonomous AI agent that:
- ✅ Generates social media posts using **local LLMs** (Ollama)
- ✅ Posts to **Mastodon** (open source Twitter)
- ✅ Sends approvals via **Matrix** (open source Slack)
- ✅ Uses **LangGraph** for agentic workflows with human-in-the-loop
- ✅ **100% open source** - no API keys needed!

---

## 🚀 Quick Start (5 Minutes)

### Prerequisites
- Python 3.10+
- Docker & Docker Compose (optional but recommended)
- 8GB RAM minimum (for local LLM)

### Option 1: Docker Setup (Easiest)

```bash
# Clone the repo
git clone <your-repo-url>
cd social-media-agent

# Start all services
docker-compose up -d

# Install Ollama model
docker exec social-agent-ollama ollama pull llama3.2

# Check status
curl http://localhost:8000/api/health
```

### Option 2: Local Setup

```bash
# 1. Install Ollama (Local LLM)
# macOS/Linux:
curl -fsSL https://ollama.com/install.sh | sh

# Pull a model
ollama pull llama3.2

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Create environment file
cp .env.example .env

# 4. Run the API server
python src/main.py

# 5. (Optional) Run scheduler
python src/scheduler.py
```

---

## 📦 Component Setup

### 1. Ollama (Local LLM) ⭐

**Why**: Run AI models locally without API keys!

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull models (choose one or more)
ollama pull llama3.2        # 2GB - Fast, good quality
ollama pull mistral         # 4GB - Great performance
ollama pull mixtral         # 26GB - Best quality

# Test it
ollama run llama3.2 "Write a social media post about AI"
```

**Available models**: https://ollama.com/library

---

### 2. Mastodon (Open Source Twitter)

**Option A: Use Public Instance** (Easiest)

1. Go to https://joinmastodon.org/servers
2. Pick an instance (e.g., mastodon.social)
3. Create account
4. Run setup via API:

```bash
curl -X POST http://localhost:8000/api/setup/mastodon \
  -H "Content-Type: application/json" \
  -d '{
    "instance_url": "https://mastodon.social",
    "username": "your@email.com",
    "password": "yourpassword"
  }'
```

5. Save the `access_token` to `.env`:
```env
MASTODON_INSTANCE=https://mastodon.social
MASTODON_ACCESS_TOKEN=your_token_here
```

**Option B: Self-Host Mastodon** (Advanced)

```bash
# Already included in docker-compose.yml
docker-compose up mastodon-web mastodon-db mastodon-redis

# Access at http://localhost:3000
# Create admin account
docker exec mastodon-web tootctl accounts create \
  admin \
  --email admin@localhost \
  --confirmed \
  --role Owner
```

---

### 3. Matrix (Open Source Slack)

**Option A: Use Matrix.org** (Easiest)

1. Go to https://app.element.io
2. Create account
3. Create a room for approvals
4. Setup via API:

```bash
curl -X POST http://localhost:8000/api/setup/matrix \
  -H "Content-Type: application/json" \
  -d '{
    "homeserver": "https://matrix.org",
    "username": "yourusername",
    "password": "yourpassword"
  }'
```

5. Save credentials to `.env`:
```env
MATRIX_HOMESERVER=https://matrix.org
MATRIX_USER_ID=@yourusername:matrix.org
MATRIX_ACCESS_TOKEN=your_token_here
MATRIX_APPROVAL_ROOM=!roomid:matrix.org
```

**Option B: Self-Host Synapse** (Advanced)

```bash
# Already in docker-compose.yml
docker-compose up matrix

# Generate config
docker exec matrix-synapse \
  python -m synapse.app.homeserver \
  --server-name localhost \
  --config-path /data/homeserver.yaml \
  --generate-config \
  --report-stats=no

# Create user
docker exec matrix-synapse \
  register_new_matrix_user \
  -c /data/homeserver.yaml \
  http://localhost:8008
```

---

## 🧪 Testing the Workflow

### 1. Generate a Post

```bash
# Via API
curl -X POST http://localhost:8000/api/posts/create \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Open source AI tools",
    "platform": "mastodon"
  }'

# Response includes thread_id
{
  "success": true,
  "data": {
    "thread_id": "post_1234567890",
    "content": "🤖 The rise of open source AI...",
    "status": "pending_approval"
  }
}
```

### 2. Check Matrix for Approval Request

The agent sends an approval request to your Matrix room with:
- Generated content
- AI review score
- Reaction buttons (✅ Approve, 📝 Revise, ❌ Reject)

### 3. Approve via API

```bash
curl -X POST http://localhost:8000/api/posts/approve \
  -H "Content-Type: application/json" \
  -d '{
    "thread_id": "post_1234567890",
    "approved": true,
    "scheduled_time": "2024-01-24T10:00:00"
  }'
```

### 4. Post Gets Published!

The workflow continues automatically:
- Schedules the post
- Publishes to Mastodon
- Notifies you in Matrix

---

## 🔄 Understanding the Workflow

```
┌─────────────────┐
│  User Request   │
│  "Create post"  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 1. Generate     │  ← Ollama (Local LLM)
│    Content      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 2. AI Review    │  ← Ollama (Reviewer)
│    (Score 0-10) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 3. Human        │  ⏸️ WORKFLOW PAUSES
│    Approval     │  ← Matrix notification
│    (HITL)       │     LangGraph checkpoint
└────────┬────────┘
         │
    [Approved?]
         │
    ┌────┴────┐
    │         │
   Yes       No
    │         │
    ▼         ▼
┌────────┐  END
│Schedule│
└───┬────┘
    │
    ▼
┌────────┐
│Publish │  → Mastodon/Matrix
└────────┘
```

### Key Concepts

**LangGraph State Machine**: Each box is a "node", arrows are "edges"

**Human-in-the-Loop (HITL)**: 
- Workflow pauses at "Human Approval" node
- State saved to SQLite checkpoint
- Continues when human responds

**Checkpointing**:
```python
# Pause here 👇
interrupt_before=["human_approval"]

# Resume later with same state
workflow.ainvoke(approval_update, config)
```

---

## 📅 Automated Scheduling

The scheduler runs in the background:

```bash
# Run scheduler service
python src/scheduler.py
```

Default schedule:
- **9 AM Mon-Fri**: Morning post generation
- **4 PM Friday**: Weekly recap
- **Every 3 hours**: Trending topic check

Configure in `src/scheduler.py`:

```python
scheduler.add_job(
    func=generate_morning_post,
    trigger=CronTrigger(
        day_of_week='mon-fri',
        hour=9,
        minute=0
    )
)
```

---

## 🛠️ Development Guide

### Project Structure

```
social-media-agent/
├── src/
│   ├── main.py                    # FastAPI server
│   ├── scheduler.py               # Cron automation
│   ├── workflows/
│   │   ├── state.py              # State definitions
│   │   └── post_workflow.py      # LangGraph workflow
│   ├── agents/
│   │   └── content_generator.py  # LLM agents
│   └── integrations/
│       ├── mastodon_client.py    # Mastodon API
│       └── matrix_client.py      # Matrix API
├── data/
│   └── checkpoints.db            # SQLite checkpoints
├── docker-compose.yml
└── requirements.txt
```

### Adding New Platforms

1. Create integration in `src/integrations/`:
```python
class NewPlatformClient:
    async def post(self, content: str):
        # Implementation
```

2. Add to workflow:
```python
if state["platform"] == "newplatform":
    await new_platform.post(content)
```

3. Update state definition:
```python
platform: Literal["mastodon", "matrix", "newplatform"]
```

### Custom AI Prompts

Edit prompts in `src/agents/content_generator.py`:

```python
self.mastodon_prompt = ChatPromptTemplate.from_messages([
    ("system", "Your custom system prompt here..."),
    ("user", "Topic: {topic}\n\nYour custom instruction...")
])
```

---

## 🧪 Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run tests
pytest tests/

# Test specific component
pytest tests/test_workflow.py -v
```

Example test:
```python
import pytest
from workflows.post_workflow import SocialMediaWorkflow

@pytest.mark.asyncio
async def test_workflow_generation():
    workflow = SocialMediaWorkflow()
    result = await workflow.start_workflow(
        topic="Test topic",
        platform="mastodon"
    )
    assert result["status"] == "pending_approval"
    assert len(result["content"]) > 0
```

---

## 📊 Monitoring & Logs

### Health Check

```bash
curl http://localhost:8000/api/health
```

### View Logs

```bash
# API logs
docker logs -f social-media-agent

# Ollama logs
docker logs -f social-agent-ollama

# All services
docker-compose logs -f
```

### Check Workflow State

```bash
curl http://localhost:8000/api/posts/{thread_id}
```

---

## 🔧 Troubleshooting

### Ollama Not Responding

```bash
# Check Ollama status
curl http://localhost:11434/api/tags

# Restart Ollama
docker restart social-agent-ollama

# Pull model again
ollama pull llama3.2
```

### Matrix Connection Failed

```bash
# Test connection
curl https://matrix.org/_matrix/client/versions

# Re-authenticate
curl -X POST http://localhost:8000/api/setup/matrix ...
```

### Workflow Stuck

```bash
# Check workflow state
curl http://localhost:8000/api/posts/{thread_id}

# Approve manually
curl -X POST http://localhost:8000/api/posts/approve \
  -d '{"thread_id": "...", "approved": true}'
```

---

## 🎓 Learning Path

1. **Day 1**: Setup Ollama + basic API calls
2. **Day 2**: Understand LangGraph state machines
3. **Day 3**: Implement HITL pattern
4. **Day 4**: Add Mastodon integration
5. **Day 5**: Set up Matrix notifications
6. **Day 6**: Configure scheduling
7. **Day 7**: Customize and deploy!

---

## 📚 Resources

- **LangGraph**: https://langchain-ai.github.io/langgraph/
- **Ollama**: https://ollama.com/
- **Mastodon API**: https://docs.joinmastodon.org/api/
- **Matrix**: https://matrix.org/docs/
- **Example Repo**: https://github.com/langchain-ai/social-media-agent

---

## 🚀 Next Steps

1. **Customize AI prompts** for your brand voice
2. **Add more platforms** (Reddit, Discord, etc.)
3. **Implement A/B testing** with content variants
4. **Build analytics dashboard** for post performance
5. **Add image generation** with Stable Diffusion
6. **Create web UI** for easier management

---

## ⚖️ License

All components are open source:
- LangGraph: MIT
- Ollama: MIT
- Mastodon: AGPL
- Matrix: Apache 2.0
- This project: MIT

**You own everything. No vendor lock-in. Full control.** 🎉