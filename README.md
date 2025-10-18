# 🤖 HR Chatbot - AI-Powered Assistant

**Smart HR assistant powered by Google Gemini AI**  
Microservice architecture ready for HRMS integration

---

## 🚀 Quick Start

### 1. Start the Chatbot
```powershell
.\START_CHATBOT.ps1
```

### 2. Access the Interface
Open browser: **http://localhost:8501**

That's it! The chatbot is ready to use.

---

## 📋 Requirements

### Install Dependencies
```powershell
pip install -r requirements.txt
```

### Configure API Key
1. Copy the example environment file:
```powershell
copy .env.example .env
```

2. Edit `.env` and add your Gemini API key:
```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_actual_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

**Get free API key:** https://aistudio.google.com/app/apikey

---

## 💡 What This Does

### Three Core Features

1. **General HR Q&A**
   - Company policies, benefits, leave rules
   - Office hours, work from home policy
   - FAQ automation

2. **Personalized Employee Queries**
   - Leave balance for specific employee
   - Salary and attendance information
   - Employee-specific data

3. **Onboarding Assistance**
   - Step-by-step new hire guidance
   - Account setup instructions
   - First day preparation

---

## 👥 Who Uses This?

### Current Mode: HR Support Tool
- **Users:** HR staff and administrators
- **Purpose:** Help HR answer employee queries faster
- **Features:** Employee selector, quick questions, instant answers

### After Integration: Employee Self-Service
- **Users:** All company employees
- **Purpose:** 24/7 self-service HR queries
- **Features:** Auto-login, personalized responses, no HR needed

---

## 🔌 Integration with Main HRMS

### Simple API Integration

Your HRMS makes REST API calls to the chatbot:

```javascript
// Example: React/Vue/Angular frontend
async function askChatbot(question) {
  const response = await fetch('http://localhost:8000/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      user_id: currentUser.employeeId,  // From session
      query: question
    })
  });
  
  const data = await response.json();
  return data.response;
}
```

### Integration Options

1. **Embedded Chat Widget** (Recommended)
   - Floating chat icon in your HRMS
   - Always accessible on every page
   
2. **Dedicated Help Page**
   - Full-page chatbot interface
   - Separate help/support section
   
3. **Sidebar Panel**
   - Always-visible chat sidebar
   - Side-by-side with main content

### Configure HRMS Data Source

Edit `hrms_adapter.py` to connect to your HRMS API:
```python
HRMS_API_BASE_URL = "https://your-hrms.com/api"
HRMS_API_KEY = "your_api_key"
USE_HRMS_API = True  # Switch from JSON to live API
```

---

## 📊 Expected Impact

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| HR Support Tickets | 100/day | 30/day | 70% ↓ |
| Response Time | 2-4 hours | Instant | 100x faster |
| Employee Satisfaction | 70% | 90% | 20% ↑ |
| HR Productivity | - | - | 40% saved |

**Automated Queries:**
- Leave balance checks (40%)
- Policy questions (25%)
- Payroll queries (15%)
- Benefits info (10%)
- Process guidance (10%)

---

## 🔧 API Endpoints

### Chat
```http
POST http://localhost:8000/chat
Content-Type: application/json

{
  "user_id": "EMP001",
  "query": "What is my leave balance?"
}
```

### Health Check
```http
GET http://localhost:8000/health
```

### Employee Info
```http
GET http://localhost:8000/employee/EMP001
```

### Conversation History
```http
GET http://localhost:8000/conversation/EMP001
```

### Clear Session
```http
DELETE http://localhost:8000/session/EMP001
```

**Interactive API Docs:** http://localhost:8000/docs

---

## 📁 Project Structure

```
HR chat/
├── main.py                 # FastAPI backend
├── streamlit_ui.py         # Web interface
├── bot_core.py             # Core chatbot logic
├── llm_handler.py          # Gemini AI integration
├── session_manager.py      # Conversation memory
├── data_loader.py          # Data management
├── hrms_adapter.py         # HRMS integration
├── onboarding_flow.py      # Onboarding module
├── prompts.py              # AI prompts
├── requirements.txt        # Dependencies
├── .env                    # Configuration
├── START_CHATBOT.ps1       # Quick launcher
├── START_CHATBOT.bat       # Windows launcher
└── data/
    ├── employees.json      # Employee data
    └── policies.json       # HR policies
```

---

## 🎮 How to Use

### Testing Different Employees
Switch employees using the sidebar dropdown:
- Sarah Johnson (EMP001)
- Michael Chen (EMP002)
- Emily Rodriguez (EMP003)
- Alex Kumar (EMP004)
- Jessica Taylor (EMP005)

### Quick Questions
Click any button in the sidebar:
- "What is my leave balance?"
- "What is the work from home policy?"
- "Tell me about employee benefits"
- "How do I apply for leave?"
- "What are the office hours?"
- "I'm a new employee, how do I get started?"

### Chat Interface
Type any question in the chat input!

---

## 🛠️ Troubleshooting

### API Not Running
**Error:** "API is not running" message in Streamlit

**Solution:**
```powershell
python main.py
```
Check if server starts on port 8000

### Getting Rule-Based Responses
**Error:** Old-style responses instead of AI

**Solution:** Check `.env` file has valid Gemini API key
```powershell
# Test your API key
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print(os.getenv('GEMINI_API_KEY'))"
```

### Module Not Found
**Error:** Import errors

**Solution:**
```powershell
pip install -r requirements.txt --upgrade
```

### Port Already in Use
**Error:** "Address already in use"

**Solution:**
```powershell
# Find process
netstat -ano | findstr :8000

# Kill process (replace PID)
taskkill /PID <number> /F
```

---

## 💼 Real-World Use Cases

### Use Case 1: Leave Application Help
**Scenario:** Employee filling leave form, confused about leave type

**Without Chatbot:**
- Calls HR or sends email
- Waits 2-4 hours for response
- Form submission delayed

**With Chatbot:**
- Asks: "Which leave for doctor appointment?"
- Gets instant answer: "Use Medical Leave"
- Submits form immediately

### Use Case 2: New Employee Onboarding
**Scenario:** New hire's first day

**Without Chatbot:**
- 50-page onboarding PDF
- New hire overwhelmed
- 20+ questions to HR

**With Chatbot:**
- Auto-detects new employee
- Step-by-step guidance
- Instant answers to questions
- HR saves 3 hours per hire

### Use Case 3: Policy Questions
**Scenario:** Employee wants to know WFH policy

**Without Chatbot:**
- Searches intranet (can't find)
- Emails HR
- Waits hours

**With Chatbot:**
- Asks question
- Gets instant answer
- Takes 10 seconds

---

## 🔐 Security

### Employee Access
- Can only view their own data
- Session-based authentication
- All queries logged for audit

### HR Team Access
- Can view any employee data
- Audit trail maintained
- Role-based permissions

---

## 🚀 Deployment

### Development (Current)
```powershell
# Terminal 1
python main.py

# Terminal 2
streamlit run streamlit_ui.py
```

### Production
```powershell
# Using Uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

# Using Gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
```

---

## 📚 Additional Documentation

- **WHO_USES_THIS.md** - Visual explanation of users and use cases
- **INTEGRATION_EXPLAINED.md** - Detailed integration guide
- **PURPOSE_AND_INTEGRATION.txt** - Comprehensive Q&A
- **ARCHITECTURE_DIAGRAMS.txt** - System architecture diagrams
- **FIXES_APPLIED.md** - Recent bug fixes and improvements
- **START_HERE.txt** - Quick reference guide

---

## 🎯 Summary

**What:** AI-powered HR chatbot microservice  
**Who:** HR teams now, all employees after integration  
**Why:** 70% fewer tickets, instant answers, better experience  
**How:** Simple REST API integration with your HRMS  
**When:** Working now, integrate whenever ready  

**Built with:** FastAPI + Streamlit + Google Gemini AI

---

**Questions?** Check the documentation files or test the chatbot yourself! 🚀
