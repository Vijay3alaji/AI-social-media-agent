"""Test if .env loads correctly"""
import os
import sys
from pathlib import Path

print("Current directory:", os.getcwd())
print(".env exists?", Path(".env").exists())
print()

# Try loading
from dotenv import load_dotenv
result = load_dotenv()
print("load_dotenv() result:", result)
print()

# Check the key
key = os.getenv("GROQ_API_KEY")
if key:
    print("✅ GROQ_API_KEY found!")
    print(f"   First 30 chars: {key[:30]}...")
else:
    print("❌ GROQ_API_KEY NOT found")
    print()
    print("Checking .env file content:")
    try:
        with open(".env", "r") as f:
            content = f.read()
            if "GROQ_API_KEY" in content:
                print("✅ GROQ_API_KEY is IN the .env file")
                print("   But not loading properly!")
            else:
                print("❌ GROQ_API_KEY is NOT in the .env file")
    except FileNotFoundError:
        print("❌ .env file not found!")