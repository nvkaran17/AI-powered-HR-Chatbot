"""
FastAPI HR Chatbot Microservice
Main application entry point - Integration-ready architecture
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from contextlib import asynccontextmanager
import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables FIRST
load_dotenv()

from bot_core import HRChatbot
from data_loader import DataLoader
from session_manager import SessionManager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events"""
    # Startup
    print("🚀 Starting HR Chatbot Microservice...")
    data_loader.load_all_data()
    print("✅ Data loaded successfully")
    
    # Check LLM configuration
    llm_provider = os.getenv("LLM_PROVIDER", "none")
    gemini_key = os.getenv("GEMINI_API_KEY", "")
    if llm_provider == "gemini" and gemini_key and gemini_key != "your_gemini_api_key_here":
        print(f"🤖 AI Provider: Gemini ({os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')})")
    elif llm_provider == "openai" and os.getenv("OPENAI_API_KEY"):
        print(f"🤖 AI Provider: OpenAI ({os.getenv('LLM_MODEL', 'gpt-3.5-turbo')})")
    else:
        print("⚠️  AI Provider: Rule-based fallback (no API key configured)")
    
    print("🔌 Ready for HRMS integration")
    yield
    # Shutdown
    print("👋 Shutting down HR Chatbot Microservice...")


# Initialize FastAPI app
app = FastAPI(
    title="HR Chatbot Microservice",
    description="AI-powered HR assistant for employee queries - HRMS Integration Ready",
    version="2.0.0",
    lifespan=lifespan
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize core components
data_loader = DataLoader()
session_manager = SessionManager()
chatbot = HRChatbot(data_loader, session_manager)


class ChatRequest(BaseModel):
    """Request model for chat endpoint with session support"""
    user_id: str = Field(..., description="Employee ID")
    query: str = Field(..., description="User's question")
    session_id: Optional[str] = Field(None, description="Session ID for conversation continuity")


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    query: str
    intent: str
    response: str
    context: Dict[str, Any]
    session_id: str
    conversation_history: Optional[List[Dict[str, str]]] = None


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "HR Chatbot Microservice",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "policies_loaded": data_loader.policies is not None,
        "employees_loaded": data_loader.employees is not None,
        "timestamp": "2025-10-14"
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint for HR queries with contextual memory
    
    Args:
        request: ChatRequest containing user_id, query, and optional session_id
        
    Returns:
        ChatResponse with intent, response, context, and session information
        
    Example:
        POST /chat
        {
            "user_id": "EMP001",
            "query": "What is my leave balance?",
            "session_id": "optional-session-id"
        }
    """
    try:
        # Process the query through the chatbot with session support
        result = await chatbot.process_query(
            user_id=request.user_id,
            query=request.query,
            session_id=request.session_id
        )
        
        return ChatResponse(**result)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )


@app.post("/chat/reset")
async def reset_conversation(user_id: str, session_id: Optional[str] = None):
    """
    Reset conversation history for a user/session
    
    Args:
        user_id: Employee ID
        session_id: Optional session ID
        
    Returns:
        Confirmation message
    """
    try:
        session_manager.clear_session(user_id, session_id)
        return {
            "status": "success",
            "message": "Conversation history cleared",
            "user_id": user_id
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error resetting conversation: {str(e)}"
        )


@app.get("/intents")
async def get_intents():
    """Get list of supported intents"""
    return {
        "intents": chatbot.get_supported_intents(),
        "description": "List of intents the chatbot can handle"
    }


@app.get("/employee/{user_id}")
async def get_employee_info(user_id: str):
    """
    Get employee information (for testing)
    
    Args:
        user_id: Employee ID
        
    Returns:
        Employee data if found
    """
    employee = data_loader.get_employee(user_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
