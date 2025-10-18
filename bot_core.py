"""
HR Chatbot Core Logic
Handles intent classification, response generation, and conversation flow
"""

from typing import Dict, Any, List, Optional
import re
from data_loader import DataLoader
from prompts import PromptTemplate
from llm_handler import LLMHandler
from session_manager import SessionManager
from hrms_adapter import HRMSAdapter
from onboarding_flow import OnboardingFlowManager, OnboardingStep


class IntentClassifier:
    """Classifies user queries into predefined intents"""
    
    def __init__(self):
        """Initialize intent patterns"""
        self.intent_patterns = {
            "leave_balance": [
                r"leave\s+balance",
                r"how\s+many\s+leaves?",
                r"remaining\s+leaves?",
                r"vacation\s+days?",
                r"time\s+off",
                r"pto\s+balance"
            ],
            "policy_query": [
                r"policy",
                r"policies",
                r"rule",
                r"regulation",
                r"guideline",
                r"what\s+is\s+the.*policy",
                r"dress\s+code",
                r"work\s+from\s+home",
                r"wfh",
                r"remote\s+work"
            ],
            "onboarding_help": [
                r"onboarding",
                r"new\s+hire",
                r"joining",
                r"first\s+day",
                r"getting\s+started",
                r"orientation"
            ],
            "salary_benefits": [
                r"salary",
                r"compensation",
                r"benefits?",
                r"insurance",
                r"health\s+plan",
                r"retirement",
                r"401k",
                r"bonus"
            ],
            "attendance": [
                r"attendance",
                r"check.in",
                r"check.out",
                r"working\s+hours",
                r"timesheet"
            ],
            "performance": [
                r"performance",
                r"review",
                r"appraisal",
                r"feedback",
                r"rating"
            ],
            "general_hr": [
                r"hr",
                r"human\s+resources",
                r"contact\s+hr",
                r"help"
            ]
        }
    
    def classify(self, query: str) -> str:
        """
        Classify user query into an intent
        
        Args:
            query: User's text query
            
        Returns:
            Intent string (e.g., 'leave_balance', 'policy_query')
        """
        query_lower = query.lower()
        
        # Check each intent pattern
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    return intent
        
        # Default to general_hr if no specific intent found
        return "general_hr"


class HRChatbot:
    """Main chatbot class that orchestrates the conversation with contextual memory"""
    
    def __init__(self, data_loader: DataLoader, session_manager: SessionManager):
        """
        Initialize HR Chatbot
        
        Args:
            data_loader: DataLoader instance with HR data
            session_manager: SessionManager for conversation history
        """
        self.data_loader = data_loader
        self.session_manager = session_manager
        self.intent_classifier = IntentClassifier()
        self.prompt_template = PromptTemplate()
        self.llm_handler = LLMHandler()
        self.hrms_adapter = HRMSAdapter(data_loader)
        self.onboarding_manager = OnboardingFlowManager()
    
    async def process_query(
        self, 
        user_id: str, 
        query: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process user query with contextual memory and generate response
        
        Args:
            user_id: Employee ID
            query: User's question
            session_id: Optional session ID for conversation continuity
            
        Returns:
            Dictionary with query, intent, response, context, and session info
        """
        # Get or create session
        session = self.session_manager.get_or_create_session(user_id, session_id)
        
        # Step 1: Check if onboarding query
        onboarding_step = self.onboarding_manager.detect_onboarding_intent(query)
        if onboarding_step:
            response = self.onboarding_manager.format_onboarding_response(onboarding_step)
            intent = "onboarding_help"
            context = {
                "user_id": user_id,
                "intent": intent,
                "onboarding_step": onboarding_step.value,
                "flow_type": "guided"
            }
        else:
            # Step 2: Classify intent
            intent = self.intent_classifier.classify(query)
            
            # Step 3: Gather context based on intent (with HRMS integration)
            context = await self._gather_context(user_id, intent, session)
            
            # Step 4: Generate response with conversation history
            response = await self._generate_response(query, intent, context, session)
        
        # Add to conversation history
        session.add_message("user", query, intent)
        session.add_message("assistant", response)
        
        return {
            "query": query,
            "intent": intent,
            "response": response,
            "context": context,
            "session_id": session.session_id,
            "conversation_history": session.get_history(5)
        }
    
    async def _gather_context(
        self, 
        user_id: str, 
        intent: str,
        session: Any
    ) -> Dict[str, Any]:
        """
        Gather relevant context for the query using HRMS adapter
        
        Args:
            user_id: Employee ID
            intent: Classified intent
            session: Current conversation session
            
        Returns:
            Context dictionary with relevant data
        """
        context = {
            "user_id": user_id,
            "intent": intent,
            "conversation_history": session.get_context_string()
        }
        
        # Get employee data for personalized queries (via HRMS adapter)
        employee = await self.hrms_adapter.get_employee_data(user_id)
        
        if intent == "leave_balance" and employee:
            context["employee_name"] = employee.get("name", "Employee")
            # Use HRMS adapter for real-time data
            context["leave_balance"] = await self.hrms_adapter.get_leave_balance(user_id) or {}
            context["department"] = employee.get("department", "N/A")
        
        elif intent == "policy_query":
            # Get all policies from knowledge base
            context["policies"] = self.hrms_adapter.get_policy_data()
        
        elif intent == "onboarding_help":
            # Get onboarding policies from knowledge base
            context["onboarding_info"] = self.hrms_adapter.get_policy_data("onboarding")
        
        elif intent == "salary_benefits" and employee:
            context["employee_name"] = employee.get("name", "Employee")
            context["salary"] = employee.get("salary", "N/A")
            context["benefits"] = employee.get("benefits", [])
        
        elif intent == "attendance" and employee:
            context["employee_name"] = employee.get("name", "Employee")
            # Use HRMS adapter for real-time data
            context["attendance"] = await self.hrms_adapter.get_attendance_data(user_id) or {}
        
        elif intent == "performance" and employee:
            context["employee_name"] = employee.get("name", "Employee")
            # Use HRMS adapter for real-time data
            context["performance"] = await self.hrms_adapter.get_performance_data(user_id) or {}
        
        # Add employee basic info if available
        if employee:
            context["employee_exists"] = True
            context["employee_name"] = employee.get("name", "Employee")
        else:
            context["employee_exists"] = False
        
        return context
    
    async def _generate_response(
        self, 
        query: str, 
        intent: str, 
        context: Dict[str, Any],
        session: Any
    ) -> str:
        """
        Generate natural language response using LLM with conversation history
        
        Args:
            query: User's question
            intent: Classified intent
            context: Context dictionary
            session: Current conversation session
            
        Returns:
            Natural language response
        """
        # Build prompt using template with conversation history
        prompt = self.prompt_template.build_prompt(query, intent, context)
        
        # Generate response using LLM
        response = await self.llm_handler.generate_response(prompt)
        
        return response
    
    def get_supported_intents(self) -> List[str]:
        """Get list of supported intents"""
        return list(self.intent_classifier.intent_patterns.keys())
