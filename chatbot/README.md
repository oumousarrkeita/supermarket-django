--ARCHITECTURE--

chatbot/
├── fallback_engine.py   #  Working chatbot (rule-based, DB-driven)
├── crewai_engine.py     #  TODO: CrewAI implementation
├── views.py             # API endpoint (/api/chat/)
├── urls.py              # Routes

The chatbot communicates with the existing supermarket database:
Products
Stock quantities
Prices

--API Endpoint--

POST /api/chat/

Request:

(Json):
{
  "message": "stock RIZ25"
}

Response:

(Json)
{
  "reply": "Riz 25kg (RIZ25) → stock: 8.",
  "engine": "fallback"
}

reply: chatbot answer (French)
engine: which engine answered (fallback or later crewai)

Fallback Engine (Already Implemented)
File: chatbot/fallback_engine.py
Capabilities:
Answer stock questions
Answer price questions
Match products by SKU (recommended) or name
Uses Django ORM (safe, deterministic)
Examples:
"stock RIZ25"
"prix COCA33"
"combien reste huile"

--CrewAI Engine (To Implement)--

File: chatbot/crewai_engine.py

(Python):
def crewai_answer(message: str) -> str:
    """
    TODO:
    - Create CrewAI Agent(s)
    - Add tools to query the database (Product search, low stock, etc.)
    - Use an LLM provider via environment variables
    - Return a short French answer
    """
    raise NotImplementedError


YOUR JOB (tell me if you need help):

Create one or more CrewAI agents
Expose safe tools (no raw SQL)
Interpret natural language queries
Call Django ORM through tools
Answer in French

--Environment Variables (For CrewAI)--
Do not hardcode API keys.
Create a .env file at project root:

(Env)
OPENAI_API_KEY=your_api_key_here
Then load it inside crewai_engine.py (recommended):

(Python):
from dotenv import load_dotenv
load_dotenv()

--How to Switch from Fallback → CrewAI --

In chatbot/views.py, replace:


(Python):
reply = fallback_answer(message)
With logic like:

(Python):
try:
    reply = crewai_answer(message)
    engine = "crewai"
except NotImplementedError:
    reply = fallback_answer(message)
    engine = "fallback"

This ensures:
App never crashes
AI can be disabled safely

--Testing the Chatbot--
Run server

(Bash):
python manage.py runserver
Test via curl

(Bash):
curl -X POST http://127.0.0.1:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"stock RIZ25\"}"