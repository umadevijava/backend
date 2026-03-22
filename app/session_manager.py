"""
Session Manager for maintaining conversation history.

This module manages in-memory conversation sessions, where each session
maintains a history of user-assistant conversations.
"""

from datetime import datetime
from typing import Dict, List, Tuple
import uuid

class ConversationSession:
    """Represents a single conversation session with history."""
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.created_at = datetime.now()
        self.last_updated = datetime.now()
        self.messages: List[Dict[str, str]] = []
        
    def add_message(self, role: str, content: str) -> None:
        """
        Add a message to the conversation history.
        
        Args:
            role: Either 'user' or 'assistant'
            content: The message content
        """
        self.messages.append({
            "role": role,
            "content": content
        })
        self.last_updated = datetime.now()
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get the conversation history."""
        return self.messages.copy()
    
    def clear(self) -> None:
        """Clear the conversation history."""
        self.messages = []
        self.last_updated = datetime.now()


class SessionManager:
    """Manages multiple conversation sessions."""
    
    def __init__(self, max_sessions: int = 100, max_history_length: int = 20):
        """
        Initialize the session manager.
        
        Args:
            max_sessions: Maximum number of concurrent sessions
            max_history_length: Maximum messages per session
        """
        self.sessions: Dict[str, ConversationSession] = {}
        self.max_sessions = max_sessions
        self.max_history_length = max_history_length
    
    def create_session(self) -> str:
        """
        Create a new conversation session.
        
        Returns:
            Session ID string
        """
        if len(self.sessions) >= self.max_sessions:
            # Remove oldest session if at capacity
            oldest_session = min(
                self.sessions.items(),
                key=lambda x: x[1].last_updated
            )
            del self.sessions[oldest_session[0]]
        
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = ConversationSession(session_id)
        return session_id
    
    def get_session(self, session_id: str) -> ConversationSession | None:
        """
        Get a session by ID.
        
        Args:
            session_id: The session ID to retrieve
            
        Returns:
            ConversationSession or None if not found
        """
        return self.sessions.get(session_id)
    
    def add_message(self, session_id: str, role: str, content: str) -> bool:
        """
        Add a message to a session.
        
        Args:
            session_id: The session ID
            role: Either 'user' or 'assistant'
            content: The message content
            
        Returns:
            True if successful, False if session not found
        """
        session = self.get_session(session_id)
        if not session:
            return False
        
        session.add_message(role, content)
        
        # Trim history if too long
        if len(session.messages) > self.max_history_length:
            session.messages = session.messages[-self.max_history_length:]
        
        return True
    
    def get_history(self, session_id: str) -> List[Dict[str, str]] | None:
        """
        Get the conversation history for a session.
        
        Args:
            session_id: The session ID
            
        Returns:
            List of message dictionaries or None if session not found
        """
        session = self.get_session(session_id)
        if not session:
            return None
        return session.get_history()
    
    def clear_session(self, session_id: str) -> bool:
        """
        Clear a session's history.
        
        Args:
            session_id: The session ID
            
        Returns:
            True if successful, False if session not found
        """
        session = self.get_session(session_id)
        if not session:
            return False
        session.clear()
        return True
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session.
        
        Args:
            session_id: The session ID
            
        Returns:
            True if successful, False if session not found
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False
    
    def get_session_count(self) -> int:
        """Get the number of active sessions."""
        return len(self.sessions)


# Global session manager instance
session_manager = SessionManager()
