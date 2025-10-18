# 🔌 Integration Guide - HR Chatbot to Main HRMS

## Quick Integration Steps

### Step 1: Keep Chatbot Running as Microservice
```
Your chatbot runs separately on: http://localhost:8000
Your HRMS runs on its own port: http://your-hrms.com
They communicate via REST API calls
```

### Step 2: Add Chat Widget to Your HRMS Frontend

#### React Example:
```jsx
import { useState } from 'react';

function HRChatWidget() {
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const askChatbot = async () => {
    if (!query.trim()) return;
    
    setLoading(true);
    
    // Add user message to UI
    setMessages([...messages, { role: 'user', content: query }]);
    
    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: currentUser.employeeId, // Get from your session
          query: query
        })
      });
      
      const data = await response.json();
      
      // Add bot response to UI
      setMessages([...messages, 
        { role: 'user', content: query },
        { role: 'assistant', content: data.response }
      ]);
      
      setQuery('');
    } catch (error) {
      console.error('Chatbot error:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-widget">
      <div className="messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={msg.role}>
            {msg.content}
          </div>
        ))}
      </div>
      
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        onKeyPress={(e) => e.key === 'Enter' && askChatbot()}
        placeholder="Ask HR anything..."
      />
      
      <button onClick={askChatbot} disabled={loading}>
        {loading ? 'Thinking...' : 'Send'}
      </button>
    </div>
  );
}
```

#### Vue Example:
```vue
<template>
  <div class="chat-widget">
    <div class="messages">
      <div v-for="(msg, idx) in messages" :key="idx" :class="msg.role">
        {{ msg.content }}
      </div>
    </div>
    
    <input
      v-model="query"
      @keyup.enter="askChatbot"
      placeholder="Ask HR anything..."
    />
    
    <button @click="askChatbot" :disabled="loading">
      {{ loading ? 'Thinking...' : 'Send' }}
    </button>
  </div>
</template>

<script>
export default {
  data() {
    return {
      query: '',
      messages: [],
      loading: false
    };
  },
  methods: {
    async askChatbot() {
      if (!this.query.trim()) return;
      
      this.loading = true;
      this.messages.push({ role: 'user', content: this.query });
      
      try {
        const response = await fetch('http://localhost:8000/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            user_id: this.$store.state.user.employeeId,
            query: this.query
          })
        });
        
        const data = await response.json();
        this.messages.push({ role: 'assistant', content: data.response });
        this.query = '';
      } catch (error) {
        console.error('Chatbot error:', error);
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>
```

#### Plain JavaScript:
```javascript
async function askChatbot(question) {
  const response = await fetch('http://localhost:8000/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      user_id: getCurrentUserId(), // Your function
      query: question
    })
  });
  
  const data = await response.json();
  return data.response;
}

// Usage
const answer = await askChatbot("What is my leave balance?");
console.log(answer);
```

### Step 3: Connect to Your HRMS Database (Optional)

Edit `hrms_adapter.py`:

```python
# Current: Using local JSON files
USE_HRMS_API = False

# Change to: Using your HRMS API
USE_HRMS_API = True
HRMS_API_BASE_URL = "https://your-hrms.com/api"
HRMS_API_KEY = "your_api_key_here"
```

Then the chatbot will fetch live employee data from YOUR database instead of JSON files.

### Step 4: Security Setup

#### Add Authentication:
```python
# In main.py, add middleware
from fastapi import Header, HTTPException

async def verify_token(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    token = authorization.split(" ")[1]
    # Verify token with your HRMS auth system
    return token

# Use in endpoints
@app.post("/chat")
async def chat(request: ChatRequest, token: str = Depends(verify_token)):
    # Process chat
    pass
```

#### Ensure Data Privacy:
```python
# Validate user can only access their own data
if request.user_id != session.authenticated_user_id:
    if not session.is_hr_admin:
        raise HTTPException(status_code=403, detail="Access denied")
```

---

## Integration Options

### Option 1: Floating Chat Button (Recommended)
```
Your HRMS Page
┌──────────────────────────────┐
│ Header                       │
│ [Profile] [Leave] [Payslip]  │
│                               │
│ Main Content                  │
│                               │
│            ┌─────────────────┐│
│            │ 💬              ││ ← Floating button
│            └─────────────────┘│
└──────────────────────────────┘

CSS:
.chat-button {
  position: fixed;
  bottom: 20px;
  right: 20px;
  z-index: 1000;
}
```

### Option 2: Sidebar Panel
```
┌──────┬──────────────────────────┐
│ 💬   │  Dashboard Content       │
│      │                          │
│ Chat │  [Your HRMS content]     │
│ Panel│                          │
│      │                          │
└──────┴──────────────────────────┘
```

### Option 3: Dedicated Page
```
HRMS Menu
[Dashboard] [Leave] [Reports] [💬 Help]
                                 ↓
                        Opens full chatbot page
```

---

## API Reference

### POST /chat
Send a query to the chatbot

**Request:**
```json
{
  "user_id": "EMP001",
  "query": "What is my leave balance?"
}
```

**Response:**
```json
{
  "response": "You have 12 days of annual leave remaining.",
  "intent": "leave_balance",
  "user_id": "EMP001",
  "timestamp": "2025-10-18T10:30:00"
}
```

### GET /employee/{employee_id}
Get employee information

**Response:**
```json
{
  "employee_id": "EMP001",
  "name": "Sarah Johnson",
  "email": "sarah.johnson@company.com",
  "department": "Engineering",
  "leave_balance": {
    "annual": 12,
    "sick": 8,
    "casual": 5
  }
}
```

### GET /conversation/{user_id}
Get conversation history

**Response:**
```json
{
  "user_id": "EMP001",
  "messages": [
    {
      "role": "user",
      "content": "What is my leave balance?",
      "timestamp": "2025-10-18T10:30:00"
    },
    {
      "role": "assistant",
      "content": "You have 12 days remaining.",
      "timestamp": "2025-10-18T10:30:05"
    }
  ]
}
```

### DELETE /session/{user_id}
Clear conversation history

**Response:**
```json
{
  "message": "Session cleared successfully",
  "user_id": "EMP001"
}
```

---

## Deployment

### Production Setup

#### 1. Deploy Chatbot API
```bash
# Using Uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

# Or Gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

#### 2. Use Environment Variables
```bash
export LLM_PROVIDER=gemini
export GEMINI_API_KEY=your_key
export HRMS_API_BASE_URL=https://your-hrms.com/api
export HRMS_API_KEY=your_hrms_key
```

#### 3. Enable CORS for Your Domain
```python
# In main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-hrms.com"],  # Your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

#### 4. Add SSL/HTTPS
```bash
# Using Let's Encrypt
certbot --nginx -d chatbot.your-hrms.com
```

---

## Testing Integration

### Test API Connection:
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "EMP001",
    "query": "What is my leave balance?"
  }'
```

### Test from Browser Console:
```javascript
fetch('http://localhost:8000/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    user_id: 'EMP001',
    query: 'What is my leave balance?'
  })
})
.then(r => r.json())
.then(data => console.log(data));
```

---

## Troubleshooting

### CORS Issues
**Error:** "Access blocked by CORS policy"

**Solution:** Update CORS settings in `main.py` to allow your HRMS domain

### Authentication Issues
**Error:** "Unauthorized" or 401 errors

**Solution:** Implement token verification in chatbot API

### Slow Responses
**Error:** Chatbot takes too long to respond

**Solution:**
- Increase timeout in frontend: `timeout: 30000`
- Optimize Gemini API calls
- Add caching for common queries

---

## Recommended Rollout

### Phase 1: Internal Testing (2 weeks)
- HR team uses current Streamlit UI
- Validate all responses
- Fix any issues

### Phase 2: Beta Testing (2-4 weeks)
- Integrate chat widget in HRMS
- Enable for 20-50 employees
- Collect feedback
- Measure metrics

### Phase 3: Full Rollout (Ongoing)
- Enable for all employees
- Monitor usage and quality
- Continuous improvement

---

## Support

**Chatbot API Health:** http://localhost:8000/health  
**API Documentation:** http://localhost:8000/docs  
**Test Interface:** http://localhost:8501

---

**Questions?** All the code you need is above. Integration is as simple as making REST API calls!
