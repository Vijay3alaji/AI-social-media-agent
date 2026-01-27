"""
Test Mastodon Posting - Generate and post a real message!
"""

import asyncio
import os
import sys
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

print("="*60)
print("🚀 LIVE MASTODON POSTING TEST")
print("="*60)
print()

# Check .env
if not os.path.exists('.env'):
    print("❌ .env file not found!")
    print("Run: python setup_mastodon.py first")
    sys.exit(1)

# Load environment
from dotenv import load_dotenv
load_dotenv()

MASTODON_INSTANCE = os.getenv('MASTODON_INSTANCE')
MASTODON_ACCESS_TOKEN = os.getenv('MASTODON_ACCESS_TOKEN')

if not MASTODON_INSTANCE or not MASTODON_ACCESS_TOKEN:
    print("❌ Mastodon credentials not found in .env!")
    print()
    print("Run: python setup_mastodon.py")
    print()
    print("Or manually add to .env:")
    print("MASTODON_INSTANCE=https://mastodon.social")
    print("MASTODON_ACCESS_TOKEN=your_token_here")
    sys.exit(1)

print(f"✅ Connected to: {MASTODON_INSTANCE}")
print()

async def generate_and_post():
    """Generate content with AI and post to Mastodon"""
    
    # Import agents
    try:
        from agents.content_generator import ContentGeneratorAgent, ReviewerAgent
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure src/agents/content_generator.py exists")
        sys.exit(1)
    
    # Import Mastodon client
    from mastodon import Mastodon
    
    # Initialize
    print("1️⃣ Initializing AI agent...")
    generator = ContentGeneratorAgent(model="llama3.2")
    reviewer = ReviewerAgent(model="llama3.2")
    print("   ✅ AI agent ready")
    print()
    
    # Get topic from user
    print("2️⃣ What should I post about?")
    print()
    print("Suggestions:")
    print("  - The benefits of open source software")
    print("  - AI and machine learning trends")
    print("  - Python programming tips")
    print("  - Remote work productivity")
    print()
    
    topic = input("Enter topic (or press Enter for default): ").strip()
    
    if not topic:
        topic = "The exciting developments in open source AI"
    
    print(f"\n📝 Topic: {topic}")
    print()
    
    # Generate content
    print("3️⃣ Generating content with AI...")
    print("   (This may take 10-30 seconds)")
    print()
    
    try:
        content = await generator.generate_content(
            topic=topic,
            platform="mastodon"
        )
        
        print("✅ Content generated!")
        print()
        print("="*60)
        print("GENERATED POST:")
        print("="*60)
        print(content)
        print("="*60)
        print()
        
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        print("\nMake sure Ollama is running!")
        print("Check system tray for Ollama icon")
        sys.exit(1)
    
    # Review content
    print("4️⃣ AI reviewing content quality...")
    print()
    
    try:
        review = await reviewer.review_content(content, "mastodon")
        
        print(f"📊 AI Review:")
        print(f"   Score: {review['score']}/10")
        print(f"   Recommendation: {review['recommendation']}")
        print(f"   Feedback: {review['feedback']}")
        print()
        
    except Exception as e:
        print(f"⚠️  Review failed: {e}")
        review = {"score": 7, "recommendation": "approve"}
        print("   Continuing anyway...")
        print()
    
    # Human approval
    print("5️⃣ Human approval (that's you!)")
    print()
    
    approve = input("Post this to Mastodon? (y/n): ").strip().lower()
    
    if approve != 'y':
        print("\n❌ Posting cancelled")
        print("You can try again with: python test_mastodon_post.py")
        return
    
    print()
    
    # Post to Mastodon
    print("6️⃣ Posting to Mastodon...")
    print()
    
    try:
        mastodon = Mastodon(
            access_token=MASTODON_ACCESS_TOKEN,
            api_base_url=MASTODON_INSTANCE
        )
        
        status = mastodon.status_post(
            content,
            visibility='public'  # Options: public, unlisted, private, direct
        )
        
        print("="*60)
        print("🎉 SUCCESS! YOUR POST IS LIVE!")
        print("="*60)
        print()
        print(f"✅ Posted to: {MASTODON_INSTANCE}")
        print(f"✅ Post ID: {status['id']}")
        print(f"✅ View at: {status['url']}")
        print()
        print(f"Posted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Show stats
        print("📊 Post Stats:")
        print(f"   Characters: {len(content)}")
        print(f"   AI Score: {review['score']}/10")
        print()
        
        return status
        
    except Exception as e:
        print(f"❌ Posting failed: {e}")
        print()
        print("Troubleshooting:")
        print("1. Check your internet connection")
        print("2. Verify token in .env is correct")
        print("3. Try logging in to web interface")
        return None


async def main():
    """Main function"""
    try:
        result = await generate_and_post()
        
        if result:
            print("="*60)
            print("NEXT STEPS")
            print("="*60)
            print()
            print("Want to automate this?")
            print()
            print("1. Schedule posts: python src\\scheduler.py")
            print("2. Use API: python src\\main.py")
            print("3. Generate more: python test_mastodon_post.py")
            print()
            print("🎊 Congrats on your AI-powered post!")
        
    except KeyboardInterrupt:
        print("\n\n❌ Cancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())