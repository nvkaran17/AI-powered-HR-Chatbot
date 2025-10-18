"""
Streamlit UI for HR Chatbot
Simple web interface for testing the chatbot
"""

import streamlit as st
import httpx
import asyncio
from datetime import datetime


# Configuration
API_BASE_URL = "http://localhost:8000"


def init_session_state():
    """Initialize session state variables"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "user_id" not in st.session_state:
        st.session_state.user_id = "EMP001"


def check_api_health():
    """Check if API is available"""
    try:
        response = httpx.get(f"{API_BASE_URL}/health", timeout=5.0)
        return response.status_code == 200
    except:
        return False


async def send_message_async(user_id: str, query: str):
    """Send message to chatbot API"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{API_BASE_URL}/chat",
            json={"user_id": user_id, "query": query}
        )
        return response.json()


def send_message(user_id: str, query: str):
    """Synchronous wrapper for sending messages"""
    return asyncio.run(send_message_async(user_id, query))


def main():
    """Main Streamlit app"""
    st.set_page_config(
        page_title="HR Chatbot",
        page_icon="🤖",
        layout="wide"
    )
    
    init_session_state()
    
    # Sidebar
    with st.sidebar:
        st.title("⚙️ Settings")
        
        # API Status
        api_status = check_api_health()
        status_color = "🟢" if api_status else "🔴"
        status_text = "Connected" if api_status else "Disconnected"
        st.markdown(f"**API Status:** {status_color} {status_text}")
        
        if not api_status:
            st.error("⚠️ API is not running. Please start the FastAPI server.")
            st.code("python main.py", language="bash")
        
        st.divider()
        
        # Employee Selection
        st.subheader("👤 Employee")
        employee_options = {
            "Sarah Johnson (EMP001)": "EMP001",
            "Michael Chen (EMP002)": "EMP002",
            "Emily Rodriguez (EMP003)": "EMP003",
            "Alex Kumar (EMP004)": "EMP004",
            "Jessica Taylor (EMP005)": "EMP005"
        }
        
        selected_employee = st.selectbox(
            "Select Employee",
            options=list(employee_options.keys())
        )
        st.session_state.user_id = employee_options[selected_employee]
        
        st.divider()
        
        # Quick Questions
        st.subheader("💡 Quick Questions")
        quick_questions = [
            "What is my leave balance?",
            "What is the work from home policy?",
            "Tell me about employee benefits",
            "How do I apply for leave?",
            "What are the office hours?",
            "I'm a new employee, how do I get started?"
        ]
        
        for question in quick_questions:
            if st.button(question, key=f"quick_{question}", use_container_width=True):
                # Add to messages and trigger rerun
                st.session_state.messages.append({
                    "role": "user",
                    "content": question,
                    "timestamp": datetime.now()
                })
                
                try:
                    response = send_message(st.session_state.user_id, question)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response["response"],
                        "intent": response.get("intent", "unknown"),
                        "timestamp": datetime.now()
                    })
                except Exception as e:
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": f"❌ Error: {str(e)}",
                        "intent": "error",
                        "timestamp": datetime.now()
                    })
                
                st.rerun()
        
        st.divider()
        
        # Clear Chat
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.rerun()
    
    # Main Content
    st.title("🤖 HR Chatbot Assistant")
    st.markdown("*Your friendly AI assistant for HR questions*")
    
    if not api_status:
        st.warning("⚠️ Please start the FastAPI server to use the chatbot.")
        return
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat Input
    if prompt := st.chat_input("Ask me anything about HR..."):
        # Add user message
        st.session_state.messages.append({
            "role": "user",
            "content": prompt,
            "timestamp": datetime.now()
        })
        
        # Display user message immediately
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get bot response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = send_message(st.session_state.user_id, prompt)
                    
                    # Display response
                    st.markdown(response["response"])
                    
                    # Add to chat history
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response["response"],
                        "intent": response.get("intent", "unknown"),
                        "timestamp": datetime.now()
                    })
                    
                except Exception as e:
                    error_msg = f"❌ Error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg,
                        "intent": "error",
                        "timestamp": datetime.now()
                    })
    
    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: gray; font-size: 0.9em;'>
        <p>HR Chatbot Microservice v2.0.0 | AI-Powered with Gemini</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
