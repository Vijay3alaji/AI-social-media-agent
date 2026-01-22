import streamlit as st
import requests
import json
from datetime import datetime

# --- CONFIGURATION ---
API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="AI Social Agent", page_icon="🤖", layout="wide")

st.title("🤖 AI Social Media Manager")
st.markdown("Automated content generation with Human-in-the-Loop control.")

# --- SIDEBAR: STATUS ---
with st.sidebar:
    st.header("System Status")
    try:
        health = requests.get(f"{API_URL}/api/health").json()
        st.success(f"API: {health['api']}")
        st.info(f"Ollama: {health['components'].get('ollama', 'unknown')}")
    except:
        st.error("⚠️ API is Offline")
        st.stop()

# --- SESSION STATE ---
if "current_post" not in st.session_state:
    st.session_state.current_post = None

# --- SECTION 1: CREATE POST ---
st.subheader("1. Generate New Post")
col1, col2 = st.columns([3, 1])

with col1:
    topic = st.text_input("What should we post about?", placeholder="e.g., The future of open source AI")

with col2:
    platform = st.selectbox("Platform", ["mastodon", "matrix", "both"])

if st.button("✨ Generate Content", type="primary"):
    with st.spinner("🤖 Thinking... (This uses Llama 3.2, give it a moment)"):
        try:
            payload = {"topic": topic, "platform": platform}
            response = requests.post(f"{API_URL}/api/posts/create", json=payload)
            
            if response.status_code == 200:
                data = response.json()["data"]
                st.session_state.current_post = data
                st.success("Content generated!")
            else:
                st.error(f"Error: {response.text}")
        except Exception as e:
            st.error(f"Connection Failed: {e}")

st.divider()

# --- SECTION 2: REVIEW & APPROVE ---
if st.session_state.current_post:
    post = st.session_state.current_post
    
    st.subheader("2. Human Review")
    
    # Layout: Content on left, AI Stats on right
    c1, c2 = st.columns([2, 1])
    
    with c1:
        st.markdown("### 📝 Generated Content")
        st.info(post["content"])
        
    with c2:
        st.markdown("### 📊 AI Review")
        score = post["review"]["score"]
        
        # Color code the score
        if score >= 8:
            st.metric("Quality Score", f"{score}/10", delta="Excellent")
        elif score >= 5:
            st.metric("Quality Score", f"{score}/10", delta="Okay", delta_color="off")
        else:
            st.metric("Quality Score", f"{score}/10", delta="Needs Work", delta_color="inverse")
            
        st.caption(f"**AI Feedback:** {post['review']['feedback']}")

    # Approval Controls
    st.markdown("### 🚦 Decision")
    
    with st.form("approval_form"):
        feedback = st.text_area("Human Feedback (Optional)", placeholder="Add instructions for revision...")
        schedule_time = st.text_input("Schedule Time (ISO Format)", placeholder="Leave empty to post NOW")
        
        c_approve, c_revise, c_reject = st.columns(3)
        
        with c_approve:
            approved = st.form_submit_button("✅ Approve & Publish", type="primary")
        with c_revise:
            revise = st.form_submit_button("🔄 Request Revision")
        with c_reject:
            rejected = st.form_submit_button("❌ Reject")
            
    # Handle Button Clicks
    if approved:
        with st.spinner("Publishing..."):
            payload = {
                "thread_id": post["thread_id"],
                "approved": True,
                "feedback": feedback if feedback else None,
                "scheduled_time": schedule_time if schedule_time else None
            }
            res = requests.post(f"{API_URL}/api/posts/approve", json=payload)
            if res.status_code == 200:
                st.success("✅ Post Published Successfully!")
                st.json(res.json())
                # Clear session to start over
                st.session_state.current_post = None
            else:
                st.error("Failed to publish.")

    if revise:
        with st.spinner("Revising..."):
            payload = {
                "thread_id": post["thread_id"],
                "approved": False,
                "feedback": feedback if feedback else "Please improve this."
            }
            res = requests.post(f"{API_URL}/api/posts/approve", json=payload)
            if res.status_code == 200:
                st.warning("🔄 Sent back for revision! (Feature in progress)")
                st.session_state.current_post = None

    if rejected:
        st.error("❌ Post Rejected.")
        st.session_state.current_post = None