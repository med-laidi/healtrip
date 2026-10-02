# HealTrip AI — Patient Decision Assistant

HealTrip AI is a prototype of an AI-powered Patient Decision Assistant designed to help users describe their symptoms, provide relevant information, ask clarifying questions, and identify an appropriate next step.

The prototype focuses on demonstrating a clean and scalable architecture combining:

* React frontend
* Django REST Framework backend
* PostgreSQL
* AI Agent architecture
* Tool calling
* Gemini + Groq fallback
* JWT authentication
* Structured AI responses
* Automated testing
* Arabic / English support

The goal of this prototype is not to provide medical diagnosis, but to demonstrate how an AI-assisted healthcare workflow can be designed with controlled data access and predictable backend behavior.

---

# 1. Project Overview

A user can start a conversation with a message such as:

> "I have chest pain and I'm not sure whether I should see a cardiologist, go to the ER, or seek a second opinion."

The assistant analyzes the information provided and can:

1. Understand the user's situation.
2. Ask relevant follow-up questions.
3. Collect structured assessment information.
4. Detect potential emergency situations.
5. Search available doctors and hospitals when provider information is required.
6. Return information based on actual database records.
7. Continue the conversation until enough information is available.

The AI is intentionally restricted from inventing doctors, hospitals, or provider information.

---

# 2. Main Objectives

The prototype was designed around the following engineering objectives:

* Separate frontend, backend, AI and data responsibilities.
* Keep healthcare provider information under backend control.
* Prevent the LLM from directly accessing the database.
* Use tools/functions for provider searches.
* Handle AI provider failures gracefully.
* Support multiple languages.
* Return structured AI responses instead of relying on free-form text only.
* Protect API endpoints using authentication.
* Make the system testable and extensible.

---

# 3. Technology Stack

## Frontend

* React
* Vite
* JavaScript
* React Router

## Backend

* Python
* Django
* Django REST Framework
* Simple JWT

## Database

* PostgreSQL

## AI

* Google Gemini
* Groq

## Testing

* Pytest
* pytest-django
* unittest.mock

---

# 4. Architecture

The application follows a layered client-server architecture.

```text
                         ┌──────────────────────┐
                         │     React / Vite     │
                         │                      │
                         │   Chat Interface     │
                         │   Arabic / English   │
                         └──────────┬───────────┘
                                    │
                              HTTP / JWT
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │    Django / DRF      │
                         │                      │
                         │ Authentication       │
                         │ Chat API             │
                         │ Agent orchestration  │
                         └──────────┬───────────┘
                                    │
                       ┌────────────┴────────────┐
                       │                         │
                       ▼                         ▼
              ┌────────────────┐       ┌──────────────────┐
              │   PostgreSQL   │       │    AI Agent      │
              │                │       │                  │
              │ Doctors        │       │ Gemini           │
              │ Hospitals      │       │ Groq fallback    │
              │ Specialities   │       │ Structured output│
              │ Conversations  │       └────────┬─────────┘
              └────────────────┘                │
                                               │
                                              Tools
                                               │
                                               ▼
                                  ┌────────────────────────┐
                                  │      Backend Tools     │
                                  │                        │
                                  │ search_doctors         │
                                  │ search_hospitals       │
                                  │ get_doctor_details     │
                                  │ get_hospital_details   │
                                  └────────────────────────┘
```

The AI Agent does not directly access PostgreSQL.

Instead, provider-related information is retrieved through predefined backend tools.

This creates a clear separation between:

```text
LLM reasoning
      ↓
Backend tool
      ↓
Database query
      ↓
Validated database result
      ↓
LLM response
```

---

# 5. AI Agent Design

The AI Agent is responsible for conversation understanding and decision workflow.

The agent receives contextual information such as:

* Current user message
* Conversation history
* Previously collected assessment information
* Current language
* Required assessment fields
* Optional assessment fields
* Emergency state
* Validation state

The agent returns a structured response.

Example:

```json
{
  "message": "Can you tell me when the chest pain started?",
  "status": "collecting_information",
  "language": "english",
  "validation": false,
  "assessment": {
    "symptoms": ["chest pain"],
    "severity": 5,
    "duration": null,
    "location": "chest"
  }
}
```

---

# 6. AI Agent Workflow

The AI Agent follows a controlled workflow instead of simply sending the user's message directly to an LLM and returning the generated text.

The agent progressively collects the information required to understand the user's situation, determines the current workflow state, and uses backend tools when external data is required.

```text
                           User Message
                                │
                                ▼
                     ┌────────────────────┐
                     │   Django Chat API  │
                     └─────────┬──────────┘
                               │
                               ▼
                     ┌────────────────────┐
                     │   Load Context     │
                     │                    │
                     │ Conversation       │
                     │ Assessment         │
                     │ Language           │
                     │ Current state      │
                     └─────────┬──────────┘
                               │
                               ▼
                     ┌────────────────────┐
                     │     AI Agent       │
                     │                    │
                     │ Understand message │
                     │ Analyze assessment │
                     │ Determine next step│
                     └─────────┬──────────┘
                               │
                    ┌──────────┼───────────┐
                    │          │           │
                    ▼          ▼           ▼
              More data    Emergency   Provider data
                needed       detected      needed
                    │          │           │
                    ▼          ▼           ▼
             Ask question   Emergency     Tool Call
                              flow           │
                                             ▼
                                      Backend Tool
                                             │
                                             ▼
                                        PostgreSQL
                                             │
                                             ▼
                                       Tool Result
                                             │
                    ┌────────────────────────┘
                    │
                    ▼
              Agent continues
                    │
                    ▼
          Structured AI Response
                    │
                    ▼
              Django Backend
                    │
          ┌─────────┴─────────┐
          │                   │
          ▼                   ▼
   Update Assessment    Store Response
          │                   │
          └─────────┬─────────┘
                    ▼
                React UI
                    │
                    ▼
                  User
```

## Workflow Steps

### 1. Receive the user message

The user sends a message through the React chat interface.

Example:

```text
"I have chest pain and I'm not sure whether I should see a cardiologist."
```

The request is sent to the Django Chat API.

---

### 2. Build the agent context

Before calling the AI provider, the backend provides the agent with the relevant context:

* Current user message
* Previous conversation messages
* Previously collected assessment
* Current language
* Required information
* Optional information
* Emergency state
* Validation state

This prevents the agent from treating every message as an isolated request.

---

### 3. Analyze the current state

The agent determines what should happen next.

For example:

```text
Missing information?
        │
        ├── Yes → Ask a clarification question
        │
        └── No
             │
             ▼
       Emergency indicators?
             │
        ┌────┴────┐
        │         │
       Yes        No
        │         │
        ▼         ▼
    Emergency   Continue
                  │
                  ▼
        Provider information needed?
                  │
             ┌────┴────┐
             │         │
            Yes        No
             │         │
             ▼         ▼
          Tool Call   Response
```

---

### 4. Ask clarification questions

If important information is missing, the agent does not immediately provide a recommendation.

Instead, it asks a targeted question.

For example:

```text
User:
"I have chest pain."

Agent:
"When did the chest pain start?"
```

The answer is then added to the structured assessment.

---

### 5. Detect potential emergency situations

The backend and agent workflow can identify configured emergency/red-flag conditions.

If an emergency state is triggered, the response follows the emergency workflow instead of continuing normal provider recommendation logic.

```text
Assessment
    │
    ▼
Red flag detected
    │
    ▼
Emergency state
    │
    ▼
Emergency response
```

---

### 6. Use a tool when provider information is required

The agent does not invent doctors or hospitals.

If provider information is needed, it requests a backend tool.

For example:

```json
{
  "tool": "search_doctors",
  "arguments": {
    "speciality": "Cardiology",
    "city": "Riyadh"
  }
}
```

The backend executes the tool.

```text
AI Agent
   │
   │ search_doctors(...)
   ▼
Backend Tool
   │
   ▼
PostgreSQL
   │
   ▼
Existing doctors
   │
   ▼
Tool result
   │
   ▼
AI Agent
```

---

### 7. Generate the structured response

After processing the available information, the agent returns a structured response containing:

```json
{
  "message": "...",
  "status": "recommendation",
  "language": "english",
  "validation": false,
  "assessment": {
    "symptoms": [],
    "severity": null,
    "duration": null,
    "location": null
  }
}
```

The backend validates this structure before returning the result to the frontend.

---

### 8. Update the conversation state

The backend stores the user's message and the assistant's response.

The structured assessment is also updated so that future messages can continue from the current state.

```text
User message
     │
     ▼
Conversation
     │
     ├── User message
     ├── Assistant response
     ├── User message
     └── Assistant response
              │
              ▼
       Patient Assessment
```

---

## Example End-to-End Workflow

A simplified example:

```text
User:
"I have chest pain."

        ↓

Agent:
"How long have you had the chest pain?"

        ↓

User:
"About two hours."

        ↓

Agent:
"How severe is it from 1 to 10?"

        ↓

User:
"7."

        ↓

Agent
        │
        ├── Update assessment
        │
        ├── Check emergency conditions
        │
        └── Determine next workflow state

        ↓

If provider information is required:

search_doctors(
    speciality="Cardiology",
    city="..."
)

        ↓

PostgreSQL

        ↓

Available database records

        ↓

Agent

        ↓

Structured recommendation / next step

        ↓

React Chat UI
```

The important architectural principle is that the **LLM controls language understanding and agent reasoning**, while the **backend controls authentication, workflow state, database access, tools and provider data**.

# 7. Assessment Structure

The AI maintains a structured patient assessment.

Current fields include:

```json
{
  "symptoms": [],
  "severity": null,
  "duration": null,
  "location": null
}
```

This allows the system to progressively collect information instead of treating every user message as an isolated request.

For example:

```text
User:
I have chest pain.

        ↓

Agent:
When did the pain start?

        ↓

User:
About two hours ago.

        ↓

Agent:
How severe is the pain from 1 to 10?

        ↓

Assessment:
symptoms = ["chest pain"]
duration = "2 hours"
severity = ...
location = "chest"
```

---

# 8. Tool Calling

The agent can use backend tools when provider information is required.

Available tools:

```text
search_doctors
search_hospitals
get_doctor_details
get_hospital_details
```

The tools are implemented as backend Python functions.

The AI does not generate provider information itself.

---

# 9. Doctor Search Tool

The `search_doctors` tool supports filtering by:

```text
speciality
city
```

Example tool input:

```json
{
  "speciality": "Cardiology",
  "city": "Riyadh"
}
```

The backend performs the database query and returns existing active doctors.

Example result:

```json
[
  {
    "id": 1,
    "name": "Example Doctor",
    "speciality": "Cardiology",
    "hospital": "Example Hospital",
    "city": "Riyadh"
  }
]
```

The values above are only examples.

---

# 10. Hospital Search Tool

The `search_hospitals` tool can search using:

```text
speciality
city
```

Example:

```json
{
  "speciality": "Cardiology",
  "city": "Riyadh"
}
```

The backend searches active hospitals and can associate hospitals with doctors from the requested speciality.

---

# 11. Provider Details

Specific provider information can be retrieved through:

```text
get_doctor_details
get_hospital_details
```

For example:

```json
{
  "doctor_id": 1
}
```

or:

```json
{
  "hospital_id": 1
}
```

The backend verifies that the requested provider exists and is active before returning its information.

---

# 12. Preventing AI Hallucinations

One of the main design decisions was to prevent the LLM from inventing healthcare providers.

The AI model does not have direct database access.

Instead:

```text
             AI Agent
                │
                │ needs provider information
                ▼
          Backend Tool
                │
                ▼
           PostgreSQL
                │
                ▼
       Existing database records
                │
                ▼
          Tool response
                │
                ▼
             AI Agent
```

The system prompt also explicitly instructs the model not to invent doctors, hospitals or provider information.

If a provider is not present in the database, the backend tool cannot return it as an existing provider.

This provides a stronger boundary than simply asking the model to "not hallucinate".

---

# 13. AI Provider Strategy

The prototype uses two AI providers.

### Primary provider

Google Gemini.

### Fallback provider

Groq.

The flow is:

```text
                 User request
                      │
                      ▼
                 AI Agent
                      │
                      ▼
                    Gemini
                      │
             ┌────────┴────────┐
             │                 │
          Success            Failure
             │                 │
             ▼                 ▼
          Response            Groq
                               │
                               ▼
                            Response
```

This allows the application to continue working when the primary provider encounters temporary issues such as quota or availability errors.

Configuration errors are handled separately from temporary provider failures.

---

# 14. Error Handling

The backend classifies AI-related errors into different categories.

Examples include:

```text
429 → Rate limit / quota
504 → Timeout
502 → Invalid or empty provider response
500 → Configuration error
503 → Unexpected service/provider failure
```

The goal is to avoid exposing raw provider errors directly to the user while still allowing the backend to return an appropriate HTTP response.

---

# 15. API Architecture

The main API endpoints include:

## Authentication

```text
POST /api/token/
POST /api/token/refresh/
POST /api/token/verify/
```

## Current user

```text
GET /api/me/
```

## User creation

```text
POST /post-user/
```

## Chat

```text
POST /post-chate/
```

## Conversations

```text
/conversations/
```

The API is protected using JWT authentication where authentication is required.

---

# 16. Chat Data Flow

A typical chat request follows this flow:

```text
User
 │
 │ message
 ▼
React
 │
 │ POST /post-chate/
 ▼
Django REST API
 │
 ├── Authenticate user
 │
 ├── Get/create conversation
 │
 ├── Store user message
 │
 ├── Load assessment state
 │
 ▼
AI Agent
 │
 ├── Analyze message
 │
 ├── Check workflow state
 │
 ├── Request missing information
 │
 └── Use tools when provider data is required
 │
 ▼
AI Provider
 │
 ▼
Structured response
 │
 ▼
Django
 │
 ├── Update assessment
 │
 └── Store assistant response
 │
 ▼
React
 │
 ▼
User
```

---

# 17. Database Structure

The main provider-related models are:

```text
Speciality
    │
    │
    ▼
 Doctor ───────────────► Hospital
```

## Speciality

Stores medical specialities.

Main fields:

```text
id
name
description
```

## Doctor

Stores doctors associated with a speciality and hospital.

Main fields:

```text
id
name
speciality
hospital
is_active
```

## Hospital

Stores hospital information.

Main fields:

```text
id
name
city
country
address
emergency_available
phone
is_active
```

The `is_active` field allows inactive providers to remain in the database without being returned by normal searches.

---

# 18. Conversation Data

The backend also stores conversation-related information.

A conversation contains messages associated with the authenticated user.

The patient assessment is maintained separately so that structured information collected during the conversation can be reused by the agent.

Conceptually:

```text
User
 │
 ▼
Conversation
 │
 ├── Message
 ├── Message
 ├── Message
 │
 ▼
Patient Assessment
 ├── symptoms
 ├── severity
 ├── duration
 └── location
```

---

# 19. Authentication & Security

The API uses JWT authentication.

The frontend obtains an access token through the authentication endpoint and sends it with protected requests.

Example:

```http
Authorization: Bearer <access_token>
```

The backend identifies the authenticated Django user before processing protected requests.

Sensitive configuration such as:

* AI API keys
* Database credentials

is stored in environment variables rather than hard-coded in the source code.

---

# 20. Arabic / English Support

The agent supports:

```text
English
Arabic
```

The response contains an explicit language field:

```json
{
  "language": "english"
}
```

or:

```json
{
  "language": "arabic"
}
```

The frontend is designed to support the two languages from the UI/workflow perspective.

The language is also passed to the AI agent so that the response can remain consistent with the user's selected language.

---

# 21. Initial Database Data

The project includes Django management commands for initializing provider data.

Add doctors:

```bash
python3 manage.py add_doctors
```

Add hospitals:

```bash
python3 manage.py add_hospitals
```

These commands populate the database with initial data required to test the provider search functionality.

The actual dataset is intentionally not documented here; the commands are the source used to initialize the development database.

---

# 22. Testing

The backend contains automated tests using Pytest and pytest-django.

Tests cover:

* JSON response parsing
* AI output validation
* Invalid agent responses
* Tool execution
* Unknown tools
* Tool errors
* Tool argument normalization
* Gemini success
* Gemini → Groq fallback
* AI provider failures
* Configuration errors
* Arabic responses
* Emergency workflow state
* Validation workflow
* Chat API
* Authentication
* Provider tools

Run the complete test suite:

```bash
pytest -v
```

Run agent tests:

```bash
pytest tests/test_agent.py -v
```

Run tool tests:

```bash
pytest tests/test_tools.py -v
```

Run chat tests:

```bash
pytest tests/test_chat.py -v
```

---

# 23. Environment Configuration

The project uses two `.env` files.

## Backend

Create:

```text
backend/.env
```

Example:

```env
GEMINI_API_KEY="your_gemini_api_key"
GROQ_API_KEY="your_groq_api_key"

DB_NAME=healtrip
DB_USER=healtrip
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432

TEST_DB_NAME=test_healtrip
```

The values shown above are examples only.

## Frontend

Create:

```text
frontend/.env
```

Example:

```env
VITE_API_URL=http://localhost:8000/
```

The frontend variable points to the Django API.

Environment files should not be committed to Git.

---

# 24. Getting Started

## Backend

```bash
cd backend

python3 -m venv venv

source venv/bin/activate

pip install -r requirements.txt
```

Configure:

```text
backend/.env
```

Then configure PostgreSQL and run:

```bash
python3 manage.py migrate
```

Initialize provider data:

```bash
python3 manage.py add_doctors
python3 manage.py add_hospitals
```

Start the backend:

```bash
python3 manage.py runserver
```

The backend runs by default on:

```text
http://localhost:8000/
```

---

## Frontend

Open another terminal:

```bash
cd frontend
npm install
```

Create:

```text
frontend/.env
```

Example:

```env
VITE_API_URL=http://localhost:8000/
```

Start the frontend:

```bash
npm run dev
```

The frontend runs by default on:

```text
http://localhost:5173/
```

---

# 25. Complete Local Workflow

The complete development workflow is:

```text
1. Start PostgreSQL
        ↓
2. Configure backend/.env
        ↓
3. Configure frontend/.env
        ↓
4. Install backend dependencies
        ↓
5. Run Django migrations
        ↓
6. Add doctors
        ↓
7. Add hospitals
        ↓
8. Start Django
        ↓
9. Install frontend dependencies
        ↓
10. Start React/Vite
        ↓
11. Open the frontend
```

---

# 26. Technical Decisions

## Why Django REST Framework?

Django REST Framework provides:

* Authentication
* REST APIs
* ORM integration
* Database management
* Validation
* Mature ecosystem

It also allows the AI Agent to remain behind the backend rather than exposing AI provider credentials to the frontend.

## Why PostgreSQL?

PostgreSQL provides a reliable relational structure for:

* Doctors
* Hospitals
* Specialities
* Users
* Conversations
* Assessments

It also makes provider filtering and relationships straightforward.

## Why backend tools instead of direct LLM database access?

The backend remains the source of truth.

The LLM decides when it needs information, but the backend decides what information actually exists.

This separation reduces hallucination risk and makes the system easier to audit and extend.

## Why structured AI responses?

Structured responses allow the frontend and backend to work with explicit states instead of trying to interpret arbitrary AI-generated text.

---

# 27. Assumptions & Limitations

This is a technical prototype and not a production medical system.

The prototype does not attempt to:

* Diagnose medical conditions.
* Replace a physician.
* Provide definitive medical treatment.
* Automatically access external healthcare systems.
* Provide real-time hospital availability.
* Process real medical records.

The provider database is a controlled development dataset.

The emergency workflow is intended to demonstrate the architecture and safety-oriented flow rather than serve as a certified medical triage system.

---

# 28. Future Improvements

Possible extensions include:

* Production-grade observability
* More granular permissions
* Rate limiting
* Audit logs
* Advanced medical knowledge retrieval with validated sources
* RAG with curated medical documentation
* Streaming AI responses
* Appointment scheduling
* Provider availability
* Geolocation-based provider search
* More advanced assessment schemas
* Human review workflows
* Production monitoring
* Containerized deployment
* CI/CD pipeline
* Kubernetes deployment

---

# 29. Summary

HealTrip AI demonstrates a full-stack architecture where:

```text
React
  ↓
Django REST API
  ↓
AI Agent
  ↓
Gemini / Groq
  ↓
Backend Tools
  ↓
PostgreSQL
```

The main architectural principle is to keep the **LLM responsible for language understanding and reasoning**, while keeping **business rules, authentication, provider data and database access under backend control**.

This makes the prototype easier to test, maintain and extend while reducing the risk of the AI generating provider information that does not exist in the database.
# AI-medical-agent
# AI-medical-agent
