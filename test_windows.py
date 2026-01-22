"""
Windows-Compatible Test Script
Tests all components locally without any setup
"""

import asyncio
import os
import sys

# FIX: Add src directory to Python path for Windows
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

print("=" * 60)
print("AI Social Media Agent - Local Testing (Windows)")
print("=" * 60)
print()

def test_ollama():
    """Test Ollama local LLM"""
    print("🤖 Testing Ollama (Local LLM)")
    
    try:
        from langchain_ollama import ChatOllama
        
        # Try to connect
        llm = ChatOllama(
            model="llama3.2",
            base_url=os.getenv("OLLAMA_HOST", "http://localhost:11434")
        )
        
        # Test generation (sync version for Windows)
        response = llm.invoke("Say hello in 5 words")
        
        print("✅ Ollama is working!")
        print(f"Response: {response.content}")
        return True
        
    except Exception as e:
        print(f"❌ Ollama error: {e}")
        print("\n[Fix]:")
        print("1. Install Ollama from: https://ollama.com/download")
        print("2. Pull model: ollama pull llama3.2")
        print("3. Make sure Ollama is running (check system tray)")
        return False


async def test_content_generation():
    """Test content generation agent"""
    print("\n✍️ Testing Content Generation")
    
    try:
        from agents.content_generator import ContentGeneratorAgent
        
        agent = ContentGeneratorAgent(model="llama3.2")
        
        print("Generating content...")
        content = await agent.generate_content(
            topic="Open source AI tools",
            platform="mastodon"
        )
        
        print("✅ Content generated!")
        print(f"\nGenerated Post:\n{'-'*50}\n{content}\n{'-'*50}")
        return True
        
    except Exception as e:
        print(f"❌ Generation error: {e}")
        print("\n[Fix]:")
        print("Make sure you have copied src/agents/content_generator.py")
        return False


async def test_ai_review():
    """Test AI reviewer"""
    print("\n🔍 Testing AI Review")
    
    try:
        from agents.content_generator import ReviewerAgent
        
        reviewer = ReviewerAgent(model="llama3.2")
        
        test_content = "🤖 AI is transforming how we work! #AI #Tech"
        
        print("Reviewing content...")
        review = await reviewer.review_content(test_content, "mastodon")
        
        print("✅ Review complete!")
        print(f"Score: {review['score']}/10")
        print(f"Feedback: {review['feedback']}")
        print(f"Recommendation: {review['recommendation']}")
        return True
        
    except Exception as e:
        print(f"❌ Review error: {e}")
        return False


async def test_workflow():
    """Test LangGraph workflow state"""
    print("\n🔄 Testing LangGraph Workflow State")
    
    try:
        from workflows.state import create_initial_state
        
        state = create_initial_state(
            topic="Testing the workflow",
            platform="mastodon"
        )
        
        print("✅ Workflow state created!")
        print(f"Post ID: {state['post_id']}")
        print(f"Topic: {state['topic']}")
        print(f"Status: {state['approval_status']}")
        return True
        
    except Exception as e:
        print(f"❌ Workflow error: {e}")
        print("\n[Fix]:")
        print("Make sure you have copied src/workflows/state.py")
        return False


async def test_full_workflow():
    """Test complete workflow end-to-end"""
    print("\n🚀 Testing Full Workflow (No External Services)")
    
    try:
        from workflows.state import create_initial_state
        from agents.content_generator import ContentGeneratorAgent, ReviewerAgent
        
        # Create initial state
        initial_state = create_initial_state(
            topic="Testing AI social media agent",
            platform="mastodon"
        )
        
        print("\n[Workflow Steps]")
        print("1. Generate content ⏳")
        
        generator = ContentGeneratorAgent()
        reviewer = ReviewerAgent()
        
        # Step 1: Generate
        print("   Generating...")
        content = await generator.generate_content(
            initial_state["topic"],
            initial_state["platform"]
        )
        print("✅ 1. Content generated")
        
        # Step 2: Review
        print("2. AI review ⏳")
        print("   Reviewing...")
        review = await reviewer.review_content(content, "mastodon")
        print("✅ 2. AI review complete")
        
        # Step 3: Would pause for human approval
        print("⏸️  3. Would request human approval (HITL checkpoint)")
        
        # Display results
        print("\n" + "="*60)
        print("RESULTS")
        print("="*60)
        print(f"\nGenerated Content:\n{'-'*50}\n{content}\n{'-'*50}")
        print(f"\nAI Review:")
        print(f"  Score: {review['score']}/10")
        print(f"  Recommendation: {review['recommendation']}")
        print(f"  Feedback: {review['feedback']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Workflow error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def async_main():
    """Run all async tests"""
    results = {
        "Content Generation": False,
        "AI Review": False,
        "Workflow State": False,
        "Full Workflow": False
    }
    
    results["Content Generation"] = await test_content_generation()
    results["AI Review"] = await test_ai_review()
    results["Workflow State"] = await test_workflow()
    results["Full Workflow"] = await test_full_workflow()
    
    return results


def main():
    """Run all tests"""
    
    # Test 1: Ollama (sync)
    ollama_result = test_ollama()
    
    # Tests 2-5: Async tests
    async_results = {}
    
    if ollama_result:
        try:
            # Run async tests
            async_results = asyncio.run(async_main())
        except Exception as e:
            print(f"\n❌ Async test error: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("\n⚠️  Skipping other tests - Ollama must be running")
    
    # Combine results
    results = {"Ollama": ollama_result}
    results.update(async_results)
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test}")
    
    print("="*60)
    
    total = sum(results.values())
    print(f"\nPassed: {total}/{len(results)} tests")
    
    if total == len(results):
        print("\n🎉 All tests passed! You're ready to go!")
        print("\nNext steps:")
        print("1. Run API server: python src\\main.py")
        print("2. Visit: http://localhost:8000/docs")
        print("3. Generate your first post!")
    else:
        print("\n⚠️  Some tests failed. Check errors above.")
        print("\nCommon fixes:")
        print("1. Make sure all files are copied from artifacts")
        print("2. Verify Ollama is running (check system tray)")
        print("3. Run: set PYTHONPATH=%CD%\\src")
        print("4. Or use: python test_windows.py")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTests interrupted")
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()