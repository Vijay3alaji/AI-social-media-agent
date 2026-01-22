# 🤖 AI Social Media Agent

**Autonomous social media agent with human-in-the-loop approval**

Build AI agents that generate, review, and schedule social media posts automatically - all with **100% open source tools** and **no API keys required**!

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![LangGraph](https://img.shields.io/badge/LangGraph-latest-green.svg)](https://langchain-ai.github.io/langgraph/)

---

## ✨ Features

- 🤖 **Local AI** - Uses Ollama (Llama 3, Mistral, etc.) - no API keys!
- 🦣 **Mastodon Integration** - Open source Twitter alternative
- 🔷 **Matrix Notifications** - Open source Slack alternative  
- 🔄 **LangGraph Workflows** - Agentic orchestration with state machines
- ⏸️ **Human-in-the-Loop** - AI suggests, you approve
- 📅 **Automated Scheduling** - Cron-like content generation
- 💾 **SQLite Checkpoints** - Persistent workflow state
- 🎯 **Tool Calling** - AI agents that use external APIs
- 🧪 **100% Testable** - Works completely offline

---

## 🎯 What This Teaches You

### Core Concepts
1. **Agentic Workflows** - Build multi-step AI workflows
2. **LangGraph** - State machines for AI agents
3. **Human-in-the-Loop (HITL)** - AI with human oversight
4. **Tool Calling** - LLMs that use external APIs
5. **Checkpointing** - Persistent workflow state
6. **Async Python** - Modern async/await patterns

### Tech Stack (All Open Source!)
- **LangGraph** - Workflow orchestration
- **Ollama** - Local LLM runtime
- **FastAPI** - Modern Python web framework
- **Mastodon** - Federated social network
- **Matrix** - Decentralized messaging
- **APScheduler** - Cron automation

---

## 🚀 Quick Start (5 Minutes)

### 1️⃣ One Command Setup

```bash
# Clone and setup everything
git clone https://github.com/yourusername/social-media-agent.git
cd social-media-agent
chmod +x quickstart.sh
./quickstart.sh
```

This will:
✅ Install Ollama and download AI model  
✅ Set up Python environment  
✅ Install dependencies  
✅ Run tests  
✅ Start the API server

### 2️⃣ Configure Platforms

**Mastodon** (Use public instance or self-host):
```bash
curl -X POST http://localhost:8000/api/setup/mastodon \
  -H "Content-Type: application/json" \
  -d '{
    "instance_url": "https://mastodon.social",
    "username": "your@email.com",
    "password": "yourpassword"
  }'
```

**Matrix** (Use matrix.org or self-host):
```bash
curl -X POST http://localhost:8000/api/setup/matrix \
  -H "Content-Type: application/json" \
  -d '{
    "homeserver": "https://matrix.org",
    "username": "yourusername",
    "password": "yourpassword"
  }'
```

Save the tokens to `.env` file.

### 3️⃣ Generate Your First Post

```bash
curl -X POST http://localhost:8000/api/posts/create \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "The benefits of open source AI",
    "platform": "mastodon"
  }'
```

✅ AI generates content  
✅ AI reviews for quality  
✅ Sends approval request to Matrix  
✅ You approve via API or Matrix reactions  
✅ Post publishes automatically!

---

## 📖 How It Works

### The Workflow

```
User Request → Generate Content → AI Review → Human Approval → Schedule → Publish
                  (Ollama)         (Ollama)      (Matrix)                (Mastodon)
                                                   ⏸️ Pauses here
```

### Human-in-the-Loop Pattern

```python
# LangGraph workflow with checkpoint
workflow.compile(
    checkpointer=SqliteSaver(),
    interrupt_before=["human_approval"]  # ⏸️ Pause here
)

# Run until human approval needed
result = await workflow.ainvoke(initial_state, config)
# Workflow pauses, state saved to SQLite

# Human approves via API
updated = await workflow.ainvoke(approval, config)
# Workflow continues from checkpoint
```

### State Management

```python
class PostState(TypedDict):
    topic: str                    # Input
    platform: str                 # Where to post
    generated_content: str        # AI generated
    ai_review_score: float        # 0-10 quality score
    approval_status: str          # pending/approved/rejected
    scheduled_time: str           # When to post
    posting_status: str           # Status tracking
```

---

## 🏗️ Project Structure

```
social-media-agent/
├── src/
│   ├── main.py                     # FastAPI server
│   ├── scheduler.py                # Cron automation
│   ├── workflows/
│   │   ├── state.py               # State definitions
│   │   └── post_workflow.py       # LangGraph workflow
│   ├── agents/
│   │   └── content_generator.py   # LLM agents
│   └── integrations/
│       ├── mastodon_client.py     # Mastodon API
│       └── matrix_client.py       # Matrix protocol
├── data/
│   └── checkpoints.db             # SQLite workflow state
├── tests/                          # Test suite
├── docker-compose.yml             # All services
├── requirements.txt               # Python deps
└── quickstart.sh                  # Setup script
```

---

## 🧪 Testing

### Run All Tests
```bash
python test_locally.py
```

Tests:
- ✅ Ollama connection
- ✅ Content generation
- ✅ AI review
- ✅ Workflow state
- ✅ Full workflow simulation

### Unit Tests
```bash
pytest tests/ -v
```

---

## 📅 Automated Scheduling

The scheduler runs automated content generation:

```bash
# Start scheduler service
python src/scheduler.py
```

**Default Schedule:**
- 🌅 **9 AM Mon-Fri**: Generate morning post
- 📊 **4 PM Friday**: Weekly recap
- 🔥 **Every 3 hours**: Check trending topics

**Customize** in `src/scheduler.py`:

```python
scheduler.add_job(
    func=generate_content,
    trigger=CronTrigger(hour=9, minute=0),
    id='my_custom_job'
)
```

---

## 🔧 Configuration

Edit `.env` file:

```bash
# Ollama (Local LLM)
OLLAMA_HOST=http://localhost:11434

# Mastodon
MASTODON_INSTANCE=https://mastodon.social
MASTODON_ACCESS_TOKEN=your_token

# Matrix
MATRIX_HOMESERVER=https://matrix.org
MATRIX_USER_ID=@user:matrix.org
MATRIX_ACCESS_TOKEN=your_token
MATRIX_APPROVAL_ROOM=!room:matrix.org

# Database
CHECKPOINT_DB=./data/checkpoints.db

# AI Settings
AI_TEMPERATURE=0.7
MIN_AI_SCORE=5.0
MAX_ITERATIONS=3
```

---

## 🐳 Docker Deployment

Full stack with Docker Compose:

```bash
# Start all services
docker-compose up -d

# Services:
# - Ollama (AI)
# - Mastodon (Social)
# - Matrix (Notifications)
# - API Server
# - PostgreSQL
# - Redis

# Pull AI model
docker exec social-agent-ollama ollama pull llama3.2

# View logs
docker-compose logs -f
```

---

## 📚 API Documentation

### Start API Server
```bash
python src/main.py
```

**Interactive Docs**: http://localhost:8000/docs

### Endpoints

**Create Post**
```bash
POST /api/posts/create
{
  "topic": "AI trends 2024",
  "platform": "mastodon"
}
```

**Approve Post**
```bash
POST /api/posts/approve
{
  "thread_id": "post_123",
  "approved": true,
  "scheduled_time": "2024-01-24T10:00:00"
}
```

**Check Status**
```bash
GET /api/posts/{thread_id}
```

**Health Check**
```bash
GET /api/health
```

---

## 🎓 Learning Path

### Week 1: Foundations
- **Day 1**: Set up Ollama, run local LLM
- **Day 2**: Build basic LangGraph workflow
- **Day 3**: Implement HITL pattern
- **Day 4**: Add state persistence

### Week 2: Integrations
- **Day 5**: Integrate Mastodon API
- **Day 6**: Set up Matrix notifications
- **Day 7**: Build scheduler service

### Week 3: Advanced
- **Day 8**: Add content variants (A/B testing)
- **Day 9**: Implement analytics
- **Day 10**: Build web dashboard
- **Day 11**: Deploy to production

---

## 🔍 Key Concepts Explained

### 1. Agentic Workflows

Agents are AI systems that can:
- Make decisions
- Use tools
- Plan multi-step tasks
- Learn from feedback

```python
# Agent decides next action based on state
def route_approval(state):
    if state["ai_score"] < 5:
        return "revise"
    return "request_approval"
```

### 2. Human-in-the-Loop

AI proposes, humans approve:
- Reduces AI mistakes
- Maintains brand voice
- Builds trust
- Enables learning

### 3. Tool Calling

LLMs can use external tools:
- Post to Mastodon
- Send Matrix messages
- Query databases
- Make API calls

### 4. State Machines

LangGraph models workflows as graphs:
- **Nodes** = Actions (generate, review, post)
- **Edges** = Transitions
- **State** = Shared data
- **Checkpoints** = Pause points

---

## 🛠️ Customization

### Add New Platform

```python
# 1. Create integration
class NewPlatformClient:
    async def post(self, content: str):
        # Your implementation
        pass

# 2. Add to workflow
async def publish_node(state):
    if state["platform"] == "newplatform":
        await new_platform.post(state["content"])
```

### Custom AI Prompts

```python
# Edit agents/content_generator.py
self.custom_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a {style} content creator..."),
    ("user", "Topic: {topic}")
])
```

### Add Content Filters

```python
async def content_filter_node(state):
    # Custom filtering logic
    if has_banned_words(state["content"]):
        return {"approval_status": "rejected"}
    return state
```

---

## 🤝 Contributing

We welcome contributions!

1. Fork the repo
2. Create feature branch: `git checkout -b feature/amazing`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push: `git push origin feature/amazing`
5. Open Pull Request

---

## 📄 License

MIT License - see [LICENSE](LICENSE)

All components are open source:
- LangGraph: MIT
- Ollama: MIT  
- Mastodon: AGPL
- Matrix: Apache 2.0

**You own everything. No vendor lock-in.**

---

## 🙏 Acknowledgments

- [LangChain](https://github.com/langchain-ai/langchain) - AI framework
- [Ollama](https://ollama.com/) - Local LLM runtime
- [Mastodon](https://joinmastodon.org/) - Federated social network
- [Matrix](https://matrix.org/) - Decentralized messaging
- Original concept inspired by [social-media-agent](https://github.com/langchain-ai/social-media-agent)

---

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/social-media-agent/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/social-media-agent/discussions)
- **Matrix Room**: `#social-agent:matrix.org`

---

## 🚀 What's Next?

- [ ] Add image generation (Stable Diffusion)
- [ ] Build web dashboard
- [ ] Implement analytics
- [ ] Add more platforms (Discord, Reddit)
- [ ] Multi-language support
- [ ] A/B testing framework
- [ ] Team collaboration features

---

**Built with ❤️ for the open source community**

⭐ Star this repo if you find it useful!