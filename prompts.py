"""
Prompt Templates for LLM
Defines system prompts and response templates
"""

from typing import Dict, Any


class PromptTemplate:
    """Manages prompt templates for different intents"""
    
    def __init__(self):
        """Initialize prompt templates"""
        self.system_prompt = """You are a friendly and professional HR assistant chatbot. 
Your role is to help employees with HR-related queries in a warm, empathetic, and clear manner.
Always be respectful, concise, and helpful. Use the provided context to give accurate information.
If you don't have enough information, politely say so and suggest contacting HR directly."""
    
    def build_prompt(self, query: str, intent: str, context: Dict[str, Any]) -> str:
        """
        Build a complete prompt for the LLM with conversation history
        
        Args:
            query: User's question
            intent: Classified intent
            context: Context dictionary with relevant data
            
        Returns:
            Complete prompt string
        """
        # Start with system prompt
        prompt = f"{self.system_prompt}\n\n"
        
        # Add conversation history if available
        if context.get("conversation_history"):
            prompt += f"Previous Conversation:\n{context['conversation_history']}\n\n"
        
        # Add intent-specific instructions
        if intent == "leave_balance":
            prompt += self._build_leave_balance_prompt(query, context)
        elif intent == "policy_query":
            prompt += self._build_policy_query_prompt(query, context)
        elif intent == "onboarding_help":
            prompt += self._build_onboarding_prompt(query, context)
        elif intent == "salary_benefits":
            prompt += self._build_salary_benefits_prompt(query, context)
        elif intent == "attendance":
            prompt += self._build_attendance_prompt(query, context)
        elif intent == "performance":
            prompt += self._build_performance_prompt(query, context)
        else:
            prompt += self._build_general_prompt(query, context)
        
        return prompt
    
    def _build_leave_balance_prompt(self, query: str, context: Dict[str, Any]) -> str:
        """Build prompt for leave balance queries"""
        employee_name = context.get("employee_name", "there")
        leave_balance = context.get("leave_balance", {})
        
        prompt = f"""Intent: Leave Balance Query

User Question: {query}

Employee Information:
- Name: {employee_name}
- Leave Balance: {leave_balance}

Please provide a friendly response about the employee's leave balance. 
Include the specific numbers and be encouraging."""
        
        return prompt
    
    def _build_policy_query_prompt(self, query: str, context: Dict[str, Any]) -> str:
        """Build prompt for policy queries"""
        policies = context.get("policies", {})
        
        prompt = f"""Intent: Policy Query

User Question: {query}

Available Policies:
{self._format_policies(policies)}

Please provide a clear, concise answer about the relevant policy. 
If multiple policies are relevant, mention them all. Be professional and helpful."""
        
        return prompt
    
    def _build_onboarding_prompt(self, query: str, context: Dict[str, Any]) -> str:
        """Build prompt for onboarding queries"""
        onboarding_info = context.get("onboarding_info", {})
        
        prompt = f"""Intent: Onboarding Help

User Question: {query}

Onboarding Information:
{self._format_dict(onboarding_info)}

Please provide helpful, welcoming guidance for the new employee. 
Make them feel excited and supported about joining the company."""
        
        return prompt
    
    def _build_salary_benefits_prompt(self, query: str, context: Dict[str, Any]) -> str:
        """Build prompt for salary and benefits queries"""
        employee_name = context.get("employee_name", "there")
        benefits = context.get("benefits", [])
        
        prompt = f"""Intent: Salary & Benefits Query

User Question: {query}

Employee: {employee_name}
Benefits: {benefits}

Please provide information about salary and benefits professionally and sensitively. 
Remind them to contact HR for detailed/confidential information if needed."""
        
        return prompt
    
    def _build_attendance_prompt(self, query: str, context: Dict[str, Any]) -> str:
        """Build prompt for attendance queries"""
        employee_name = context.get("employee_name", "there")
        attendance = context.get("attendance", {})
        
        prompt = f"""Intent: Attendance Query

User Question: {query}

Employee: {employee_name}
Attendance Info: {attendance}

Please provide clear information about attendance records and expectations."""
        
        return prompt
    
    def _build_performance_prompt(self, query: str, context: Dict[str, Any]) -> str:
        """Build prompt for performance queries"""
        employee_name = context.get("employee_name", "there")
        performance = context.get("performance", {})
        
        prompt = f"""Intent: Performance Review Query

User Question: {query}

Employee: {employee_name}
Performance Info: {performance}

Please provide supportive, constructive information about performance reviews. 
Be encouraging and professional."""
        
        return prompt
    
    def _build_general_prompt(self, query: str, context: Dict[str, Any]) -> str:
        """Build prompt for general HR queries"""
        prompt = f"""Intent: General HR Query

User Question: {query}

Please provide a helpful, professional response to this general HR question. 
If you need more specific information, politely ask for clarification or 
suggest contacting HR directly."""
        
        return prompt
    
    def _format_policies(self, policies: Dict[str, Any]) -> str:
        """Format policies dictionary for prompt"""
        if not policies:
            return "No policies available"
        
        formatted = []
        for policy_name, policy_data in policies.items():
            formatted.append(f"- {policy_name}: {self._format_dict(policy_data)}")
        
        return "\n".join(formatted)
    
    def _format_dict(self, data: Dict[str, Any]) -> str:
        """Format dictionary data for prompt"""
        if not data:
            return "No data available"
        
        if isinstance(data, dict):
            items = [f"{k}: {v}" for k, v in data.items()]
            return ", ".join(items)
        return str(data)
