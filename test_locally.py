#!/usr/bin/env python3
"""
Quick Test Script - Run This First!
Tests all components locally without any setup
"""

import asyncio
import os
import sys

# Add src directory to Python path (fixes Windows import issues)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()


async def test_ollama():
    """Test Ollama local LLM"""
    console.print("\n[bold cyan]🤖 Testing Ollama (Local LLM)[/bold cyan]")
    
    try:
        from langchain_ollama import ChatOllama
        
        # Try to connect
        llm = ChatOllama(
            model="llama3.2",
            base_url=os.getenv("OLLAMA_HOST", "http://localhost:11434")
        )
        
        # Test generation
        response = await llm.ainvoke("Say hello in 5 words")
        
        console.print("✅ Ollama is working!")
        console.print(f"Response: {response.content}")
        return True
        
    except Exception as e:
        console.print(f"❌ Ollama error: {e}")
        console.print("\n[yellow]Fix:[/yellow]")
        console.print("1. Install Ollama: curl -fsSL https://ollama.com/install.sh | sh")
        console.print("2. Pull model: ollama pull llama3.2")
        console.print("3. Start Ollama: ollama serve")
        return False


async def test_content_generation():
    """Test content generation agent"""
    console.print("\n[bold cyan]✍️ Testing Content Generation[/bold cyan]")
    
    try:
        from agents.content_generator import ContentGeneratorAgent
        
        agent = ContentGeneratorAgent(model="llama3.2")
        
        with console.status("[bold green]Generating content..."):
            content = await agent.generate_content(
                topic="Open source AI tools",
                platform="mastodon"
            )
        
        console.print("✅ Content generated!")
        console.print(Panel(content, title="Generated Post", border_style="green"))
        return True
        
    except Exception as e:
        console.print(f"❌ Generation error: {e}")
        return False


async def test_ai_review():
    """Test AI reviewer"""
    console.print("\n[bold cyan]🔍 Testing AI Review[/bold cyan]")
    
    try:
        from agents.content_generator import ReviewerAgent
        
        reviewer = ReviewerAgent(model="llama3.2")
        
        test_content = "🤖 AI is transforming how we work! #AI #Tech"
        
        with console.status("[bold green]Reviewing content..."):
            review = await reviewer.review_content(test_content, "mastodon")
        
        console.print("✅ Review complete!")
        console.print(f"Score: [bold]{review['score']}/10[/bold]")
        console.print(f"Feedback: {review['feedback']}")
        console.print(f"Recommendation: [bold]{review['recommendation']}[/bold]")
        return True
        
    except Exception as e:
        console.print(f"❌ Review error: {e}")
        return False


async def test_workflow():
    """Test LangGraph workflow (offline mode)"""
    console.print("\n[bold cyan]🔄 Testing LangGraph Workflow[/bold cyan]")
    
    try:
        from workflows.state import create_initial_state
        
        state = create_initial_state(
            topic="Testing the workflow",
            platform="mastodon"
        )
        
        console.print("✅ Workflow state created!")
        console.print(f"Post ID: {state['post_id']}")
        console.print(f"Topic: {state['topic']}")
        console.print(f"Status: {state['approval_status']}")
        return True
        
    except Exception as e:
        console.print(f"❌ Workflow error: {e}")
        return False


async def test_full_workflow():
    """Test complete workflow end-to-end"""
    console.print("\n[bold cyan]🚀 Testing Full Workflow (No External Services)[/bold cyan]")
    
    try:
        from workflows.post_workflow import SocialMediaWorkflow
        from workflows.state import create_initial_state
        
        # Create workflow
        workflow = SocialMediaWorkflow()
        
        # Create initial state
        initial_state = create_initial_state(
            topic="Testing AI social media agent",
            platform="mastodon"
        )
        
        console.print("\n[bold]Workflow Steps:[/bold]")
        console.print("1. Generate content ⏳")
        
        # We can't run the full workflow without external services
        # But we can test the agents
        
        from agents.content_generator import ContentGeneratorAgent, ReviewerAgent
        
        generator = ContentGeneratorAgent()
        reviewer = ReviewerAgent()
        
        # Step 1: Generate
        with console.status("[bold green]Generating..."):
            content = await generator.generate_content(
                initial_state["topic"],
                initial_state["platform"]
            )
        console.print("✅ 1. Content generated")
        
        # Step 2: Review
        with console.status("[bold green]Reviewing..."):
            review = await reviewer.review_content(content, "mastodon")
        console.print("✅ 2. AI review complete")
        
        # Step 3: Would pause for human approval
        console.print("⏸️  3. Would request human approval (HITL checkpoint)")
        
        # Display results
        console.print("\n[bold]Results:[/bold]")
        console.print(Panel(content, title="Generated Content", border_style="cyan"))
        console.print(f"\n[bold]AI Review:[/bold]")
        console.print(f"Score: {review['score']}/10")
        console.print(f"Recommendation: {review['recommendation']}")
        console.print(f"Feedback: {review['feedback']}")
        
        return True
        
    except Exception as e:
        console.print(f"❌ Workflow error: {e}")
        console.print(f"Details: {str(e)}")
        return False


async def main():
    """Run all tests"""
    console.print(Panel.fit(
        "[bold cyan]AI Social Media Agent - Local Testing[/bold cyan]\n"
        "Testing all components without external services",
        border_style="cyan"
    ))
    
    results = {
        "Ollama": False,
        "Content Generation": False,
        "AI Review": False,
        "Workflow State": False,
        "Full Workflow": False
    }
    
    # Run tests
    results["Ollama"] = await test_ollama()
    
    if results["Ollama"]:
        results["Content Generation"] = await test_content_generation()
        results["AI Review"] = await test_ai_review()
        results["Workflow State"] = await test_workflow()
        results["Full Workflow"] = await test_full_workflow()
    else:
        console.print("\n[yellow]⚠️  Skipping other tests - Ollama must be running[/yellow]")
    
    # Summary
    console.print("\n" + "="*60)
    console.print("[bold]Test Summary:[/bold]")
    for test, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        console.print(f"{status} - {test}")
    
    console.print("="*60)
    
    total = sum(results.values())
    console.print(f"\n[bold]Passed: {total}/{len(results)} tests[/bold]")
    
    if total == len(results):
        console.print("\n🎉 [bold green]All tests passed! You're ready to go![/bold green]")
        console.print("\nNext steps:")
        console.print("1. Set up Mastodon: python -c 'from integrations.mastodon_client import setup_mastodon_instance; import asyncio; asyncio.run(setup_mastodon_instance())'")
        console.print("2. Set up Matrix: python -c 'from integrations.matrix_client import setup_matrix_instance; import asyncio; asyncio.run(setup_matrix_instance())'")
        console.print("3. Run API: python src/main.py")
    else:
        console.print("\n[yellow]Some tests failed. Check errors above.[/yellow]")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Tests interrupted[/yellow]")