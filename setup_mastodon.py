"""
Mastodon Manual Setup - Get Token from Web Interface
This is easier and more reliable!
"""

import os
import sys

print("="*60)
print("🦣 MASTODON SETUP - Manual Method (Easy!)")
print("="*60)
print()

print("This method uses the web interface to get your token.")
print("It's simpler and works with all Mastodon instances!")
print()

# Step 1: Choose instance
print("STEP 1: Choose your Mastodon instance")
print("="*60)
print()
print("Popular options:")
print("  1. mastodon.social (General, most popular)")
print("  2. fosstodon.org (Tech/FOSS focused)")
print("  3. hachyderm.io (Tech professionals)")
print("  4. Custom URL")
print()

choice = input("Enter number (1-4): ").strip()

instance_map = {
    "1": "https://mastodon.social",
    "2": "https://fosstodon.org",
    "3": "https://hachyderm.io"
}

if choice in instance_map:
    instance_url = instance_map[choice]
else:
    instance_url = input("Enter custom instance URL: ").strip()
    if not instance_url.startswith("http"):
        instance_url = f"https://{instance_url}"

print(f"\n✅ Using: {instance_url}")
print()

# Step 2: Get token from web
print("STEP 2: Get your access token")
print("="*60)
print()
print("Follow these steps:")
print()
print(f"1. Open your browser and go to: {instance_url}")
print()
print("2. Log in to your account (or create one)")
print()
print("3. Go to: Settings → Development")
print(f"   Direct link: {instance_url}/settings/applications")
print()
print("4. Click 'New Application'")
print()
print("5. Fill in:")
print("   - Application name: AI Social Agent")
print("   - Scopes: Check 'read' and 'write'")
print()
print("6. Click 'Submit'")
print()
print("7. Click on your new application")
print()
print("8. Copy 'Your access token' (long string of characters)")
print()

input("Press Enter when you have your token ready...")
print()

# Step 3: Enter token
print("STEP 3: Enter your access token")
print("="*60)
print()

access_token = input("Paste your access token here: ").strip()

if not access_token:
    print("\n❌ No token entered!")
    sys.exit(1)

print("\n✅ Token received!")
print()

# Step 4: Test the token
print("STEP 4: Testing connection...")
print("="*60)
print()

try:
    from mastodon import Mastodon
    
    mastodon = Mastodon(
        access_token=access_token,
        api_base_url=instance_url
    )
    
    # Test by getting account info
    account = mastodon.account_verify_credentials()
    
    print(f"✅ Successfully connected!")
    print(f"   Logged in as: @{account['username']}")
    print(f"   Display name: {account['display_name']}")
    print(f"   Followers: {account['followers_count']}")
    print()
    
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print()
    print("Troubleshooting:")
    print("1. Make sure token is copied correctly (no spaces)")
    print("2. Check that 'write' scope is enabled")
    print("3. Try creating a new application token")
    sys.exit(1)

# Step 5: Test post
print("STEP 5: Test posting")
print("="*60)
print()

test_msg = "🤖 Testing my AI Social Media Agent! This post was generated automatically. #AI #OpenSource"

print("Test message:")
print(f"  {test_msg}")
print()

post_test = input("Post this test message? (y/n): ").strip().lower()

if post_test == 'y':
    try:
        status = mastodon.status_post(test_msg, visibility='public')
        
        print("\n✅ TEST POST SUCCESSFUL!")
        print(f"   View at: {status['url']}")
        print()
        
    except Exception as e:
        print(f"\n❌ Posting failed: {e}")
        print()
        print("Make sure 'write' scope is enabled in your app settings")
        sys.exit(1)
else:
    print("\nSkipping test post.")
    print()

# Step 6: Save to .env
print("="*60)
print("SETUP COMPLETE! 🎉")
print("="*60)
print()

print("Saving to .env file...")
print()

try:
    # Read existing .env or create new
    env_lines = []
    if os.path.exists('.env'):
        with open('.env', 'r') as f:
            env_lines = f.readlines()
    
    # Remove old Mastodon config
    env_lines = [line for line in env_lines 
                 if not line.startswith('MASTODON_')]
    
    # Add new config
    env_lines.append('\n# Mastodon Configuration\n')
    env_lines.append(f'MASTODON_INSTANCE={instance_url}\n')
    env_lines.append(f'MASTODON_ACCESS_TOKEN={access_token}\n')
    
    # Write back
    with open('.env', 'w') as f:
        f.writelines(env_lines)
    
    print("✅ Saved to .env file!")
    print()
    
except Exception as e:
    print(f"⚠️  Could not auto-save: {e}")
    print()
    print("Please add these lines to your .env file manually:")
    print()
    print(f"MASTODON_INSTANCE={instance_url}")
    print(f"MASTODON_ACCESS_TOKEN={access_token}")
    print()

print("="*60)
print("YOU'RE ALL SET! 🚀")
print("="*60)
print()
print("Now you can:")
print("1. Generate and post: python test_mastodon_post.py")
print("2. Start API server: python src\\main.py")
print("3. Run scheduler: python src\\scheduler.py")
print()
print("Happy posting! 🎊")