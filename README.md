# LinkedIn Dev Card Generator

A LinkedIn profile analyzer that generates beautiful, shareable developer cards using Google ADK, Gemini 2.5 Flash, FastMCP, and FastAPI — deployable to Google Cloud Run.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent Orchestration | Google ADK |
| LLM | Gemini 2.5 Flash |
| Tools Server | FastMCP |
| Backend | FastAPI |
| Frontend | HTML/CSS (single file) |
| Deployment | Google Cloud Run |

---

## Project Structure

```
linkedin-card-generator/
  backend/
    mcp_server.py       ← MCP tools
    agent.py            ← ADK agent definition
    main.py             ← FastAPI app
    requirements.txt
    Dockerfile
  frontend/
    index.html          ← single-page UI
    Dockerfile
  docker-compose.yml
  .env
  .env.example
```

---

## Prerequisites

- Python 3.12+
- Google Cloud account + project
- Gemini API key → [aistudio.google.com](https://aistudio.google.com)
- RapidAPI key (LinkedIn Profile Data) → [rapidapi.com](https://rapidapi.com)
- Docker Desktop
- Google Cloud CLI (`gcloud`)

---

## Phase 1 — Project Setup

### Step 1.1 — Set working context

> ✅ **Action:** Open Gemini CLI and paste this prompt first to set the context for the whole project.

```text
You are an expert Python developer building a LinkedIn Dev Card Generator.
The stack is: Google ADK for agent orchestration, MCP (FastMCP) for tools,
Gemini 2.5 Flash as the LLM, FastAPI as the backend, and HTML as the frontend.
Write clean, modular Python. Prefer uv for dependency management.
```

---

### Step 1.2 — Scaffold the project

> ✅ **Action:** Create a new folder called `linkedin-card-generator` on your Desktop and open it in VS Code. Then paste this prompt in Gemini CLI.

```text
Create a complete project scaffold for a LinkedIn Dev Card Generator with this folder structure:

linkedin-card-generator/
  backend/
    mcp_server.py       (MCP tools)
    agent.py            (ADK agent definition)
    main.py             (FastAPI app with runner)
    requirements.txt
    Dockerfile
  frontend/
    index.html          (single-page UI)
    Dockerfile
  docker-compose.yml
  .env.example

Create all files with correct boilerplate — empty functions are fine,
just get the imports and structure right. Use uv for Python deps.
```

> ✅ **Action:** Copy all the generated files into your project folder in VS Code.

---

## Phase 2 — MCP Server

### Step 2.1 — Get your RapidAPI key

> ✅ **Action:** Do these steps before writing any code:
> 1. Go to [rapidapi.com](https://rapidapi.com) and sign up
> 2. Search for **"LinkedIn Profile Data"**
> 3. Subscribe to the free tier
> 4. Copy your `RAPIDAPI_KEY` from the dashboard

---

### Step 2.2 — Build MCP tools

> ✅ **Action:** Paste this prompt in Gemini CLI to build `backend/mcp_server.py`.

```text
In backend/mcp_server.py, implement a FastMCP server with exactly these 4 tools:

1. scrape_linkedin(profile_url: str) -> dict
   - Calls RapidAPI LinkedIn Profile API using RAPIDAPI_KEY from .env
   - Returns: name, headline, location, connections, current company,
     years of experience, top 5 skills, education, profile picture URL

2. analyze_profile(linkedin_data: dict) -> dict
   - Calls Gemini 2.5 Flash with the linkedin_data
   - Returns JSON with: career_vibe (1 sentence personality),
     top_skills (list of 3), fun_fact (something clever inferred
     from their career), card_theme (one of: "hustler", "corporate",
     "creative", "techie", "academic")

3. generate_card_html(profile_url: str, linkedin_data: dict, analysis: dict) -> str
   - Generates a self-contained HTML string for a beautiful LinkedIn card
   - Card shows: avatar, name, headline, career vibe sentence,
     top 3 skills as badges, connections count, current company,
     card_theme styling

4. save_card(username: str, html: str) -> str
   - Saves HTML to static/cards/{username}.html
   - Returns the relative URL path

Run with: uv run python mcp_server.py
```

> ✅ **Action:** Copy the generated `mcp_server.py` into your `backend/` folder.

---

### Step 2.3 — Create your .env file

> ✅ **Action:** Create a file called `.env` inside the `backend/` folder and add these two lines with your real keys:

```
RAPIDAPI_KEY=your_rapidapi_key_here
GEMINI_API_KEY=your_gemini_key_here
```

---

### Step 2.4 — Test MCP tools

> ✅ **Action:** Paste this prompt in Gemini CLI to test all 4 tools work correctly before moving on.

```text
Connect to my local MCP server and test it end to end:

1. Call scrape_linkedin with profile_url "https://linkedin.com/in/williamhgates"
2. Pass result into analyze_profile
3. Generate HTML card using generate_card_html
4. Print the card_theme and career_vibe from the analysis

Tell me if any tool fails and what the error is.
```

---

## Phase 3 — ADK Agent

### Step 3.1 — Build the agent

> ✅ **Action:** Paste this prompt in Gemini CLI to build `backend/agent.py`.

```text
In backend/agent.py, create an ADK Agent called "linkedin_card_agent"
using Gemini 2.5 Flash. Connect it to the MCP server at backend/mcp_server.py
using MCPToolset with StdioConnectionParams.

Use these exact correct imports (not the old ones):
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioConnectionParams

Use this exact correct Agent initialization:
Agent(
    name="linkedin_card_agent",
    model="gemini-2.5-flash",
    description="LinkedIn profile analyst and dev card generator",
    instruction="You are a LinkedIn profile analyst and dev card generator.
    When a user gives you a LinkedIn profile URL, you ALWAYS follow this
    exact sequence: first call scrape_linkedin, then analyze_profile with
    the result, then generate_card_html with all three inputs, then
    save_card. Never skip steps. Be enthusiastic about the person's career
    journey. If the profile is private or does not exist, say so clearly.",
    tools=[mcp_toolset]
)

Export the agent as: linkedin_card_agent
```

> ✅ **Action:** Copy the generated `agent.py` into your `backend/` folder.

---

### Step 3.2 — Wire up the FastAPI backend

> ✅ **Action:** Paste this prompt in Gemini CLI to build `backend/main.py`.

```text
In backend/main.py, create a FastAPI app that:

1. Imports linkedin_card_agent from agent.py
2. Sets up InMemorySessionService and InMemoryMemoryService
3. Creates a Runner bound to the agent and services
4. Exposes POST /generate endpoint that accepts {"profile_url": "linkedin.com/in/someone"}
   - Creates or reuses a session by username extracted from URL
   - Runs the agent with message "Generate a dev card for {profile_url}"
   - Returns the final card URL and HTML
5. Exposes GET /card/{username} to serve saved cards from static/cards/
6. Exposes GET /health for health checks returning {"status": "ok"}
7. Serves frontend/index.html at GET / so both run on same origin
8. Add CORS middleware allowing all origins
9. Wrap all endpoints in try/except with full traceback logging using:
   import traceback
   import logging
   logging.basicConfig(level=logging.DEBUG)

Run with: uvicorn main:app --host 0.0.0.0 --port 8080
```

> ✅ **Action:** Copy the generated `main.py` into your `backend/` folder.

---

### Step 3.3 — Install dependencies and run backend

> ✅ **Action:** Run these commands in VS Code terminal one by one:

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8080
```

> ✅ **Action:** You should see `(.venv)` at the start of the terminal line. Open browser and go to `http://localhost:8080/health` — it should return `{"status": "ok"}`.

---

## Phase 4 — Frontend

### Step 4.1 — Build the UI

> ✅ **Action:** Paste this prompt in Gemini CLI to build `frontend/index.html`.

```text
Create frontend/index.html as a single self-contained file with this UI:

- Dark background (#0a0a0a, LinkedIn dark feel)
- Centered layout, max-width 600px
- Big heading: "LinkedIn Dev Card Generator"
- Subheading: "Enter any public LinkedIn profile URL"
- Input field placeholder: "https://linkedin.com/in/username"
- "Generate Card" button (styled, animated)
- Loading state: pulsing skeleton while card generates
- Result area: render returned HTML card inline
- Share button: copies card URL to clipboard
- Error state: friendly message if profile not found

The frontend calls POST http://localhost:8080/generate with
{"profile_url": "..."} and displays the response.
Use Inter font from Google Fonts. Animate button on hover.
Card appears with fade-in. Make it look genuinely polished.
```

> ✅ **Action:** Copy the generated `index.html` into your `frontend/` folder.

---

### Step 4.2 — Serve the frontend

> ✅ **Action:** Open a **second terminal** in VS Code (keep the backend terminal running) and run:

```bash
cd frontend
python -m http.server 3000
```

> ✅ **Action:** Open browser and go to `http://localhost:3000` — do NOT open `index.html` directly as a file, it will block API calls.

---

## Phase 5 — Dockerize & Deploy

### Step 5.1 — Check Docker is running

> ✅ **Action:** Open Docker Desktop and confirm it shows **"Engine running"** at the bottom left. Then verify in terminal:

```bash
docker --version
docker-compose --version
```

---

### Step 5.2 — Write Dockerfiles

> ✅ **Action:** Paste this prompt in Gemini CLI to generate all 3 Docker files at once.

```text
Write all 3 files for my LinkedIn Card Generator docker setup:

1. backend/Dockerfile:
   - Base: python:3.12-slim
   - Install uv
   - Copy requirements.txt and install deps using pip
   - Copy all source files
   - Create static/cards directory
   - Expose port 8080
   - CMD: uvicorn main:app --host 0.0.0.0 --port 8080

2. frontend/Dockerfile:
   - Base: nginx:alpine
   - Install envsubst (gettext package)
   - Copy index.html into /usr/share/nginx/html/
   - Replace hardcoded "http://localhost:8080" with "${BACKEND_URL}"
   - On container start run envsubst then start nginx
   - Expose port 80

3. docker-compose.yml at root level:
   - Service "backend" builds from ./backend, port 8080:8080
   - Service "frontend" builds from ./frontend, port 80:80
   - Frontend depends_on backend
   - Pass to backend: RAPIDAPI_KEY=${RAPIDAPI_KEY}, GEMINI_API_KEY=${GEMINI_API_KEY}
   - Pass to frontend: BACKEND_URL=http://backend:8080

Show me all 3 complete files.
```

> ✅ **Action:** Copy the 3 generated files into your project:
> - `backend/Dockerfile`
> - `frontend/Dockerfile`
> - `docker-compose.yml` (at root level)

---

### Step 5.3 — Create root .env file

> ✅ **Action:** Create a `.env` file at the **root** of `linkedin-card-generator/` (not inside backend this time):

```
RAPIDAPI_KEY=your_rapidapi_key_here
GEMINI_API_KEY=your_gemini_key_here
```

---

### Step 5.4 — Build and test with Docker locally

> ✅ **Action:** Run from the root folder (not inside backend):

```bash
cd ..
docker-compose up --build
```

> ✅ **Action:** Open `http://localhost` in browser and test generating a card. If it works locally, you're ready to deploy.

---

### Step 5.5 — Set up Google Cloud

> ✅ **Action:** Run these commands to log in and set your project:

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
```

> ✅ **Action:** Replace `YOUR_PROJECT_ID` with your actual Google Cloud project ID from [console.cloud.google.com](https://console.cloud.google.com).

---

### Step 5.6 — Deploy backend to Cloud Run

> ✅ **Action:** Run this command — replace `xxx` with your actual keys:

```bash
gcloud run deploy linkedin-card-backend \
  --source ./backend \
  --port 8080 \
  --region us-central1 \
  --memory 512Mi \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=xxx,RAPIDAPI_KEY=xxx
```

> ✅ **Action:** Copy the backend URL from the output — it looks like `https://linkedin-card-backend-xxxx.run.app`. You need it for the next step.

---

### Step 5.7 — Deploy frontend to Cloud Run

> ✅ **Action:** Run this command — replace `<backend-url>` with the URL you copied above:

```bash
gcloud run deploy linkedin-card-frontend \
  --source ./frontend \
  --port 80 \
  --region us-central1 \
  --memory 256Mi \
  --allow-unauthenticated \
  --set-env-vars BACKEND_URL=https://linkedin-card-backend-xxxx.run.app
```

> ✅ **Action:** Copy the frontend URL from the output and open it in your browser.

---

### Step 5.8 — Verify deployment

> ✅ **Action:** Test backend health:

```bash
curl https://<your-backend-url>/health
```

Should return `{"status": "ok"}`.

> ✅ **Action:** If anything fails, paste this prompt in Gemini CLI:

```text
My Cloud Run deployment has an issue. Check and fix:

1. If backend returns 500:
   Run: gcloud run logs read linkedin-card-backend --region us-central1
   Show me the last 50 lines of logs

2. If frontend can't reach backend:
   Check CORS headers on backend /generate endpoint
   Make sure BACKEND_URL env variable is set correctly on frontend
   Make sure backend has allow-unauthenticated access enabled

3. If docker build fails:
   Show me the exact error from: docker-compose up --build
   Fix the Dockerfile that is failing

Diagnose and fix whichever issue is present.
```

---

## Common Errors & Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `No module named 'google_adk'` | Wrong import style | Use `from google.adk.runners import Runner` |
| `cannot import name 'StdioMcpServer'` | Old API name | Use `StdioConnectionParams` from `google.adk.tools.mcp_tool.mcp_toolset` |
| `Extra inputs not permitted: instructions` | Wrong param name | Use `instruction=` not `instructions=` |
| `Extra inputs not permitted: toolset` | Wrong param name | Use `tools=[]` not `toolset=` |
| `Could not import module "main"` | Wrong directory | Run `cd backend` before uvicorn |
| `500 Internal Server Error` | Backend crash | Check backend terminal for red error lines |
| `file:// URL blocked` | Wrong way to open frontend | Run `python -m http.server 3000` and open `http://localhost:3000` |
| `(.venv) missing from terminal` | Venv not activated | Run `.\.venv\Scripts\activate` first |

---

## Environment Variables Reference

| Variable | File | Description |
|----------|------|-------------|
| `GEMINI_API_KEY` | `backend/.env` | From [aistudio.google.com](https://aistudio.google.com) |
| `RAPIDAPI_KEY` | `backend/.env` | From [rapidapi.com](https://rapidapi.com) LinkedIn API |
| `GOOGLE_CLOUD_PROJECT` | Cloud Run deploy command | Your GCP project ID |
| `BACKEND_URL` | `frontend/.env` / Docker | Full URL of deployed backend |

---

## Card Themes

| Theme | Style | Triggered When |
|-------|-------|----------------|
| `hustler` | Dark, bold | Entrepreneur / founder profiles |
| `corporate` | Minimal, clean | Enterprise / executive profiles |
| `creative` | Colorful, playful | Design / marketing profiles |
| `techie` | Terminal green | Engineering / developer profiles |
| `academic` | Serif, muted | Research / education profiles |
