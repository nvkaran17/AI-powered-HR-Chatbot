"""
LLM Handler Module
Handles communication with OpenAI, Hugging Face, or Google Gemini APIs
"""

import os
from typing import Optional
import httpx


class LLMHandler:
    """Handles LLM API calls for response generation"""
    
    def __init__(self):
        """Initialize LLM handler with API configuration"""
        self.provider = os.getenv("LLM_PROVIDER", "gemini")  # "openai", "huggingface", or "gemini"
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.hf_api_key = os.getenv("HUGGINGFACE_API_KEY")
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.model = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
        self.gemini_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    
    async def generate_response(self, prompt: str) -> str:
        """
        Generate response using configured LLM
        
        Args:
            prompt: Complete prompt with context
            
        Returns:
            Generated response text
        """
        if self.provider == "gemini" and self.gemini_api_key:
            return await self._generate_gemini(prompt)
        elif self.provider == "openai" and self.openai_api_key:
            return await self._generate_openai(prompt)
        elif self.provider == "huggingface" and self.hf_api_key:
            return await self._generate_huggingface(prompt)
        else:
            # Fallback to rule-based response if no API key
            return self._generate_fallback(prompt)
    
    async def _generate_gemini(self, prompt: str) -> str:
        """
        Generate response using Google Gemini API
        
        Args:
            prompt: Complete prompt
            
        Returns:
            Generated response
        """
        try:
            # Use v1 API instead of v1beta
            url = f"https://generativelanguage.googleapis.com/v1/models/{self.gemini_model}:generateContent?key={self.gemini_api_key}"
            headers = {
                "Content-Type": "application/json"
            }
            data = {
                "contents": [{
                    "parts": [{
                        "text": f"You are a helpful HR assistant. {prompt}"
                    }]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 800,
                    "topP": 0.95,
                    "topK": 40
                }
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, headers=headers, json=data)
                response.raise_for_status()
                result = response.json()
                
                # Extract text from Gemini response
                if "candidates" in result and len(result["candidates"]) > 0:
                    candidate = result["candidates"][0]
                    if "content" in candidate and "parts" in candidate["content"]:
                        parts = candidate["content"]["parts"]
                        if len(parts) > 0 and "text" in parts[0]:
                            return parts[0]["text"].strip()
                
                return self._generate_fallback(prompt)
                
        except Exception as e:
            print(f"❌ Gemini API Error: {e}")
            return self._generate_fallback(prompt)
    
    async def _generate_openai(self, prompt: str) -> str:
        """
        Generate response using OpenAI API
        
        Args:
            prompt: Complete prompt
            
        Returns:
            Generated response
        """
        try:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.openai_api_key}",
                "Content-Type": "application/json"
            }
            data = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "You are a helpful HR assistant."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 500
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, headers=headers, json=data)
                response.raise_for_status()
                result = response.json()
                return result["choices"][0]["message"]["content"].strip()
                
        except Exception as e:
            print(f"❌ OpenAI API Error: {e}")
            return self._generate_fallback(prompt)
    
    async def _generate_huggingface(self, prompt: str) -> str:
        """
        Generate response using Hugging Face API
        
        Args:
            prompt: Complete prompt
            
        Returns:
            Generated response
        """
        try:
            # Using Hugging Face Inference API
            model = os.getenv("HF_MODEL", "mistralai/Mistral-7B-Instruct-v0.1")
            url = f"https://api-inference.huggingface.co/models/{model}"
            headers = {
                "Authorization": f"Bearer {self.hf_api_key}",
                "Content-Type": "application/json"
            }
            data = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 500,
                    "temperature": 0.7,
                    "return_full_text": False
                }
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, headers=headers, json=data)
                response.raise_for_status()
                result = response.json()
                
                # Handle different response formats
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get("generated_text", "").strip()
                return str(result)
                
        except Exception as e:
            print(f"❌ Hugging Face API Error: {e}")
            return self._generate_fallback(prompt)
    
    def _generate_fallback(self, prompt: str) -> str:
        """
        Generate rule-based fallback response
        
        Args:
            prompt: Complete prompt
            
        Returns:
            Fallback response
        """
        # Extract key information from prompt
        prompt_lower = prompt.lower()
        
        if "leave balance" in prompt_lower or "leave_balance" in prompt_lower:
            if "leave balance:" in prompt_lower:
                return self._extract_leave_response(prompt)
            return "I can help you check your leave balance. Please provide your employee ID."
        
        elif "policy" in prompt_lower:
            return self._extract_policy_response(prompt)
        
        elif "onboarding" in prompt_lower:
            return """Welcome to the team! 🎉 

I'm here to help you get started. For onboarding information, please check your email for the welcome package, or contact HR at hr@company.com. 

Some quick tips:
- Complete your profile setup
- Review company policies
- Set up your workspace
- Meet your team members

Feel free to ask me any specific questions!"""
        
        elif "salary" in prompt_lower or "benefits" in prompt_lower:
            return """I can provide general information about our compensation and benefits program. 

For specific details about your salary, please contact HR directly at hr@company.com or speak with your manager. 

Our standard benefits include:
- Health insurance
- Retirement plan
- Paid time off
- Professional development opportunities

Is there something specific you'd like to know more about?"""
        
        else:
            return """Hello! I'm your HR assistant. I can help you with:

- Leave balance inquiries
- Company policies
- Onboarding questions
- Benefits information
- General HR support

For confidential or specific matters, please contact HR directly at hr@company.com.

How can I assist you today?"""
    
    def _extract_leave_response(self, prompt: str) -> str:
        """Extract leave balance from prompt and create response"""
        try:
            # Look for leave balance in the prompt
            if "leave balance:" in prompt.lower():
                lines = prompt.split("\n")
                for line in lines:
                    if "leave balance:" in line.lower():
                        balance_info = line.split(":", 1)[1].strip()
                        return f"""Here's your current leave balance:

{balance_info}

You can use these leaves by submitting a request through the HR portal. Make sure to get approval from your manager before taking time off.

Is there anything else you'd like to know about your leaves?"""
        except Exception:
            pass
        
        return "I'd be happy to help you check your leave balance. Could you please provide your employee ID?"
    
    def _extract_policy_response(self, prompt: str) -> str:
        """Extract policy information from prompt"""
        if "available policies:" in prompt.lower():
            try:
                policies_section = prompt.split("Available Policies:")[1].split("\n\n")[0]
                return f"""Here's information about our HR policies:

{policies_section}

These policies are designed to create a fair and productive work environment. 

Would you like more details about any specific policy?"""
            except Exception:
                pass
        
        return """I can help you understand our company policies. 

Common policy areas include:
- Leave and time off
- Work from home
- Dress code
- Code of conduct
- Performance reviews

Which policy would you like to know more about?"""
