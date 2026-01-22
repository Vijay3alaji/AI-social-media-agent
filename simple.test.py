"""
Simple Test - Check files exist and can import
"""
import os
import sys

print("="*60)
print("CHECKING FILE STRUCTURE")
print("="*60)

# Check current directory
print(f"\nCurrent directory: {os.getcwd()}")

# Check if src exists
if os.path.exists("src"):
    print("✅ src/ folder exists")
else:
    print("❌ src/ folder NOT FOUND")
    print("   Run: mkdir src")
    sys.exit(1)

# Check critical files
files_to_check = [
    "src/__init__.py",
    "src/workflows/__init__.py",
    "src/agents/__init__.py",
    "src/workflows/state.py",
    "src/agents/content_generator.py",
]

print("\nChecking files:")
all_exist = True
for file in files_to_check:
    exists = os.path.exists(file)
    status = "✅" if exists else "❌"
    print(f"{status} {file}")
    if not exists:
        all_exist = False

if not all_exist:
    print("\n❌ SOME FILES ARE MISSING!")
    print("\nYou need to create these files from the artifacts:")
    print("1. src/workflows/state.py")
    print("2. src/agents/content_generator.py")
    print("\nAnd empty __init__.py files:")
    print("   type nul > src/__init__.py")
    print("   type nul > src/workflows/__init__.py")
    print("   type nul > src/agents/__init__.py")
    sys.exit(1)

print("\n" + "="*60)
print("TESTING IMPORTS")
print("="*60)

# Add src to path
sys.path.insert(0, os.path.join(os.getcwd(), 'src'))
print(f"\nPython path: {sys.path[0]}")

# Test imports one by one
print("\nTesting imports:")

# Test 1: Import state
try:
    from workflows.state import PostState
    print("✅ Can import workflows.state")
except ImportError as e:
    print(f"❌ Cannot import workflows.state: {e}")
    print("\n   Check that src/workflows/state.py has the PostState class")

# Test 2: Import content generator
try:
    from agents.content_generator import ContentGeneratorAgent
    print("✅ Can import agents.content_generator")
except ImportError as e:
    print(f"❌ Cannot import agents.content_generator: {e}")
    print("\n   Check that src/agents/content_generator.py has ContentGeneratorAgent class")

# Test 3: Try to instantiate
try:
    from agents.content_generator import ContentGeneratorAgent
    agent = ContentGeneratorAgent(model="llama3.2")
    print("✅ Can create ContentGeneratorAgent instance")
except Exception as e:
    print(f"❌ Cannot create agent: {e}")

print("\n" + "="*60)
print("OLLAMA TEST")
print("="*60)

# Test Ollama
try:
    from langchain_ollama import ChatOllama
    llm = ChatOllama(model="llama3.2")
    response = llm.invoke("Say hi")
    print("✅ Ollama is working!")
    print(f"   Response: {response.content}")
except Exception as e:
    print(f"❌ Ollama error: {e}")

print("\n" + "="*60)
print("DIAGNOSIS COMPLETE")
print("="*60)
print("\nIf all checks pass, the full test should work.")
print("If any checks fail, fix those issues first.")