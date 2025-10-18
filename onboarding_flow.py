"""
Onboarding Flow Manager
Handles guided, step-by-step onboarding conversations
"""

from typing import Dict, Any, Optional, List
from enum import Enum


class OnboardingStep(Enum):
    """Onboarding process steps"""
    START = "start"
    WELCOME = "welcome"
    DOCUMENTS = "documents"
    IT_SETUP = "it_setup"
    TEAM_INTRO = "team_intro"
    TRAINING = "training"
    POLICIES = "policies"
    COMPLETE = "complete"


class OnboardingFlowManager:
    """Manages guided onboarding conversations"""
    
    def __init__(self):
        """Initialize onboarding flow manager"""
        self.onboarding_steps = {
            OnboardingStep.START: {
                "title": "Welcome to the Team! 🎉",
                "message": """Welcome aboard! I'm here to guide you through the onboarding process.

Let's get you started with a smooth onboarding experience. Here's what we'll cover:

1. 📄 Required Documents
2. 💻 IT Setup & Equipment
3. 👥 Team Introductions
4. 📚 Training & Resources
5. 📋 Company Policies

Type 'documents' to start with document submission, or ask me any questions!""",
                "next_steps": ["documents", "it_setup", "team", "training", "policies"],
                "actions": []
            },
            
            OnboardingStep.DOCUMENTS: {
                "title": "Required Documents 📄",
                "message": """Here's a checklist of documents you need to submit:

**Mandatory Documents:**
✓ Government-issued ID (Passport/Driver's License)
✓ Social Security Card or equivalent
✓ Educational certificates
✓ Previous employment records (if applicable)
✓ Bank account details for payroll
✓ Emergency contact information

**How to Submit:**
1. Log in to the HR portal: hr.company.com/onboarding
2. Go to "Documents" section
3. Upload scanned copies (PDF format preferred)
4. Submit for verification

**Deadline:** Please submit within 7 days of joining.

Have you completed this step? Type 'yes' to continue, or ask me about specific documents.""",
                "next_steps": ["it_setup", "completed_documents"],
                "actions": ["upload_documents", "verify_documents"]
            },
            
            OnboardingStep.IT_SETUP: {
                "title": "IT Setup & Equipment 💻",
                "message": """Let's get your workspace ready!

**Your IT Equipment:**
✓ Laptop (assigned to you)
✓ Monitor, keyboard, mouse
✓ Headset for calls
✓ Access card for office entry

**Software & Accounts:**
✓ Company email: Check your welcome email
✓ Slack/Teams: For team communication
✓ HR Portal: For leave, payroll, documents
✓ Project management tools: (Team-specific)

**Setup Steps:**
1. Collect equipment from IT desk (2nd floor)
2. Set up your workstation
3. Activate your email account
4. Join company communication channels
5. Install required software (IT will assist)

**Need IT support?** Contact: it.support@company.com or ext. 2100

Ready to meet your team? Type 'team' to continue!""",
                "next_steps": ["team_intro", "completed_it"],
                "actions": ["request_equipment", "it_support"]
            },
            
            OnboardingStep.TEAM_INTRO: {
                "title": "Meet Your Team 👥",
                "message": """Time to connect with your teammates!

**Your Onboarding Buddy:**
You'll be assigned a buddy who will help you settle in. They'll reach out within 24 hours.

**Team Introduction:**
- Schedule 1:1 meetings with your direct team
- Attend the weekly team standup (check your calendar)
- Join the team lunch on Friday!

**Key People to Know:**
✓ Your Manager: Your primary point of contact
✓ HR Business Partner: For HR-related queries
✓ IT Support: For technical issues
✓ Department Head: For strategic alignment

**Tips:**
- Don't hesitate to ask questions
- Take notes during introductions
- Schedule coffee chats with team members

Want to learn about training programs? Type 'training'!""",
                "next_steps": ["training", "completed_team"],
                "actions": ["schedule_meetings", "buddy_assignment"]
            },
            
            OnboardingStep.TRAINING: {
                "title": "Training & Learning Resources 📚",
                "message": """Your learning journey starts here!

**Mandatory Training (First 30 Days):**
1. Company Orientation (Day 1) ✓
2. Safety & Compliance Training (Week 1)
3. Product/Service Overview (Week 2)
4. Department-Specific Training (Weeks 3-4)

**Learning Resources:**
✓ Online Learning Platform: learn.company.com
✓ LinkedIn Learning: Full access
✓ Annual Learning Budget: $1,500
✓ Mentorship Program: Available after 90 days

**Certifications:**
Ask your manager about relevant certifications for your role.

**Access:**
Login to the learning portal with your company email.

Ready to review company policies? Type 'policies'!""",
                "next_steps": ["policies", "completed_training"],
                "actions": ["enroll_training", "view_courses"]
            },
            
            OnboardingStep.POLICIES: {
                "title": "Company Policies 📋",
                "message": """Important policies you should know:

**Key Policies:**
1. **Code of Conduct**: Professional behavior expectations
2. **Leave Policy**: Annual, sick, and casual leave
3. **Work Hours**: Core hours and flexible working
4. **Remote Work**: WFH policy and guidelines
5. **Dress Code**: Business casual (casual Fridays)
6. **Data Security**: Confidentiality and data protection

**Where to Find Policies:**
All policies are available on the HR portal under "Policies & Guidelines"

**Acknowledgment:**
Please read and acknowledge all policies in the HR portal within 2 weeks.

**Questions?**
Feel free to ask me about any specific policy!

Ready to complete onboarding? Type 'complete'!""",
                "next_steps": ["complete", "ask_policy"],
                "actions": ["view_policies", "acknowledge_policies"]
            },
            
            OnboardingStep.COMPLETE: {
                "title": "Onboarding Complete! 🎊",
                "message": """Congratulations! You've completed the onboarding process!

**Your Checklist:**
✅ Documents submitted
✅ IT setup complete
✅ Team introductions done
✅ Training enrolled
✅ Policies reviewed

**Next Steps:**
- Focus on your role-specific goals
- Schedule regular 1:1s with your manager
- Participate in team activities
- Continue learning and growing!

**Remember:**
- I'm always here to help with HR questions
- Don't hesitate to reach out to your buddy or manager
- Your first performance review is in 90 days

**Need anything else?**
Just ask! I can help with leave policies, benefits, and more.

Welcome to the team! 🚀""",
                "next_steps": [],
                "actions": ["view_goals", "schedule_review"]
            }
        }
    
    def get_onboarding_step(
        self, 
        step: OnboardingStep = OnboardingStep.START
    ) -> Dict[str, Any]:
        """
        Get onboarding step information
        
        Args:
            step: Current onboarding step
            
        Returns:
            Step information
        """
        return self.onboarding_steps.get(step, self.onboarding_steps[OnboardingStep.START])
    
    def detect_onboarding_intent(self, query: str) -> Optional[OnboardingStep]:
        """
        Detect which onboarding step user is asking about
        
        Args:
            query: User's query
            
        Returns:
            Detected onboarding step or None
        """
        query_lower = query.lower()
        
        # Map keywords to steps
        keyword_map = {
            OnboardingStep.START: ["onboarding", "getting started", "how do i start", "new employee"],
            OnboardingStep.DOCUMENTS: ["documents", "upload", "papers", "id", "certificates"],
            OnboardingStep.IT_SETUP: ["laptop", "equipment", "it setup", "computer", "email", "account"],
            OnboardingStep.TEAM_INTRO: ["team", "meet", "buddy", "colleagues", "manager"],
            OnboardingStep.TRAINING: ["training", "learning", "courses", "certification"],
            OnboardingStep.POLICIES: ["policy", "policies", "rules", "guidelines"],
            OnboardingStep.COMPLETE: ["complete", "finish", "done"]
        }
        
        for step, keywords in keyword_map.items():
            if any(keyword in query_lower for keyword in keywords):
                return step
        
        return None
    
    def get_next_step_suggestion(self, current_step: OnboardingStep) -> str:
        """
        Get suggestion for next step
        
        Args:
            current_step: Current step
            
        Returns:
            Suggestion message
        """
        step_order = [
            OnboardingStep.START,
            OnboardingStep.DOCUMENTS,
            OnboardingStep.IT_SETUP,
            OnboardingStep.TEAM_INTRO,
            OnboardingStep.TRAINING,
            OnboardingStep.POLICIES,
            OnboardingStep.COMPLETE
        ]
        
        try:
            current_index = step_order.index(current_step)
            if current_index < len(step_order) - 1:
                next_step = step_order[current_index + 1]
                return f"Next, let's move to: {next_step.value}"
        except ValueError:
            pass
        
        return "You're all set! Let me know if you need anything else."
    
    def format_onboarding_response(
        self, 
        step: OnboardingStep,
        include_navigation: bool = True
    ) -> str:
        """
        Format complete onboarding response
        
        Args:
            step: Onboarding step
            include_navigation: Include navigation hints
            
        Returns:
            Formatted response
        """
        step_info = self.get_onboarding_step(step)
        response = f"**{step_info['title']}**\n\n{step_info['message']}"
        
        if include_navigation and step_info.get('next_steps'):
            response += "\n\n**Quick Actions:**\n"
            for next_step in step_info['next_steps'][:3]:
                response += f"- Type '{next_step}' to continue\n"
        
        return response
