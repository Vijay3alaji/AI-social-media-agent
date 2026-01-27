"""Test Mastodon posting directly"""
import os
from dotenv import load_dotenv
load_dotenv()

from mastodon import Mastodon

print("Testing Mastodon Connection...")
print("="*60)

instance = os.getenv("MASTODON_INSTANCE")
token = os.getenv("MASTODON_ACCESS_TOKEN")

print(f"Instance: {instance}")
print(f"Token: {token[:20]}..." if token else "Token: NOT FOUND")
print()

if not token or not instance:
    print("❌ Mastodon credentials missing in .env!")
    print("\nAdd these to .env:")
    print("MASTODON_INSTANCE=https://mastodon.social")
    print("MASTODON_ACCESS_TOKEN=your_token_here")
    exit(1)

try:
    # Test connection
    mastodon = Mastodon(
        access_token=token,
        api_base_url=instance
    )
    
    # Verify credentials
    account = mastodon.account_verify_credentials()
    print(f"✅ Connected as: @{account['username']}")
    print(f"   Display name: {account['display_name']}")
    print()
    
    # Test posting
    print("Posting test message...")
    status = mastodon.status_post("🧪 Test from AI Social Media Agent - Testing connection!")
    
    print(f"✅ SUCCESS! Posted to Mastodon!")
    print(f"   View at: {status['url']}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print()
    print("Common fixes:")
    print("1. Check token is correct (no spaces)")
    print("2. Make sure 'write' scope is enabled")
    print("3. Try regenerating token at:")
    print("   https://mastodon.social/settings/applications")