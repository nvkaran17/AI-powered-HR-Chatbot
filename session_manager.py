"""
Session Manager Module
Handles conversation history and contextual memory
"""

from typing import Dict, List, Optional
from datetime import datetime
import uuid


class ConversationSession:
    """Represents a conversation session with history"""
    
    def __init__(self, user_id: str, session_id: str):
        """
        Initialize conversation session
        
        Args:
            user_id: Employee ID
            session_id: Unique session identifier
        """
        self.user_id = user_id
        self.session_id = session_id
        self.history: List[Dict[str, str]] = []
        self.context: Dict[str, any] = {}
        self.created_at = datetime.now()
        self.last_activity = datetime.now()
    
    def add_message(self, role: str, content: str, intent: Optional[str] = None):
        """
        Add message to conversation history
        
        Args:
            role: 'user' or 'assistant'
            content: Message content
            intent: Detected intent (for user messages)
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        if intent:
            message["intent"] = intent
        
        self.history.append(message)
        self.last_activity = datetime.now()
    
    def get_history(self, limit: int = 10) -> List[Dict[str, str]]:
        """
        Get recent conversation history
        
        Args:
            limit: Maximum number of messages to return
            
        Returns:
            List of recent messages
        """
        return self.history[-limit:] if self.history else []
    
    def get_context_string(self) -> str:
        """
        Get conversation history as a formatted string for LLM context
        
        Returns:
            Formatted conversation history
        """
        if not self.history:
            return "No previous conversation."
        
        context_parts = []
        for msg in self.history[-5:]:  # Last 5 messages
            role = "User" if msg["role"] == "user" else "Assistant"
            context_parts.append(f"{role}: {msg['content']}")
        
        return "\n".join(context_parts)
    
    def update_context(self, key: str, value: any):
        """
        Update session context
        
        Args:
            key: Context key
            value: Context value
        """
        self.context[key] = value
        self.last_activity = datetime.now()


class SessionManager:
    """Manages multiple conversation sessions"""
    
    def __init__(self, max_sessions_per_user: int = 5):
        """
        Initialize session manager
        
        Args:
            max_sessions_per_user: Maximum concurrent sessions per user
        """
        self.sessions: Dict[str, ConversationSession] = {}
        self.max_sessions_per_user = max_sessions_per_user
    
    def get_or_create_session(
        self, 
        user_id: str, 
        session_id: Optional[str] = None
    ) -> ConversationSession:
        """
        Get existing session or create new one
        
        Args:
            user_id: Employee ID
            session_id: Optional session ID
            
        Returns:
            ConversationSession instance
        """
        # Generate session ID if not provided
        if session_id is None:
            session_id = f"{user_id}_{uuid.uuid4().hex[:8]}"
        
        # Create composite key
        key = f"{user_id}:{session_id}"
        
        # Return existing session or create new one
        if key not in self.sessions:
            self.sessions[key] = ConversationSession(user_id, session_id)
            self._cleanup_old_sessions(user_id)
        
        return self.sessions[key]
    
    def _cleanup_old_sessions(self, user_id: str):
        """
        Remove old sessions if user has too many
        
        Args:
            user_id: Employee ID
        """
        # Find all sessions for this user
        user_sessions = [
            (key, session) for key, session in self.sessions.items()
            if session.user_id == user_id
        ]
        
        # If too many sessions, remove oldest ones
        if len(user_sessions) > self.max_sessions_per_user:
            # Sort by last activity
            user_sessions.sort(key=lambda x: x[1].last_activity)
            
            # Remove oldest sessions
            to_remove = len(user_sessions) - self.max_sessions_per_user
            for key, _ in user_sessions[:to_remove]:
                del self.sessions[key]
    
    def clear_session(self, user_id: str, session_id: Optional[str] = None):
        """
        Clear session history
        
        Args:
            user_id: Employee ID
            session_id: Optional session ID (if None, clears all user sessions)
        """
        if session_id:
            key = f"{user_id}:{session_id}"
            if key in self.sessions:
                del self.sessions[key]
        else:
            # Clear all sessions for this user
            keys_to_remove = [
                key for key, session in self.sessions.items()
                if session.user_id == user_id
            ]
            for key in keys_to_remove:
                del self.sessions[key]
    
    def get_session_info(self, user_id: str) -> Dict[str, any]:
        """
        Get information about user's sessions
        
        Args:
            user_id: Employee ID
            
        Returns:
            Session information
        """
        user_sessions = [
            {
                "session_id": session.session_id,
                "message_count": len(session.history),
                "created_at": session.created_at.isoformat(),
                "last_activity": session.last_activity.isoformat()
            }
            for session in self.sessions.values()
            if session.user_id == user_id
        ]
        
        return {
            "user_id": user_id,
            "active_sessions": len(user_sessions),
            "sessions": user_sessions
        }
