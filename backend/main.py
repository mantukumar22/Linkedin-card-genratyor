import asyncio
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

import os
import re
import logging
import traceback
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
import uvicorn
from dotenv import load_dotenv

# Safe loading of environment variables
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists('.env'):
    load_dotenv('.env')
elif os.path.exists(os.path.join(BASE_DIR, ".env")):
    load_dotenv(os.path.join(BASE_DIR, ".env"))
else:
    load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import Agent only after environment variables are loaded
from google.adk.runners import Runner, types
from google.adk.sessions import InMemorySessionService
from google.adk.memory import InMemoryMemoryService
from agent import linkedin_card_agent

app = FastAPI(title="LinkedIn Dev Card Generator API")

# Add CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ADK Services and Runner
session_service = InMemorySessionService()
memory_service = InMemoryMemoryService()
APP_NAME = "linkedin_card_generator"
runner = Runner(
    app_name=APP_NAME,
    agent=linkedin_card_agent,
    session_service=session_service,
    memory_service=memory_service,
    auto_create_session=True
)

# Ensure static directory exists
STATIC_DIR = os.path.join(BASE_DIR, "static")
CARDS_DIR = os.path.join(STATIC_DIR, "cards")
os.makedirs(CARDS_DIR, exist_ok=True)

# Mount static files to serve cards
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

class ProfileRequest(BaseModel):
    profile_url: str

def extract_username(url: str) -> str:
    """Extracts lowercase sanitized username from LinkedIn URL."""
    try:
        url = url.strip().rstrip("/")
        username = url.split("/in/")[-1].split("/")[0].split("?")[0].lower()
        # Keep only safe alphanumeric characters and dashes/underscores
        username = re.sub(r'[^a-z0-9\-_]', '', username)
        return username if username else "unknown_user"
    except Exception:
        return "unknown_user"

@app.get("/health")
def health_check():
    """Returns the API health status."""
    try:
        return {"status": "ok"}
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serves the frontend/index.html single-page application at the root path."""
    try:
        frontend_path = os.path.join(os.path.dirname(BASE_DIR), "frontend", "index.html")
        if os.path.exists(frontend_path):
            with open(frontend_path, "r", encoding="utf-8") as f:
                return HTMLResponse(content=f.read())
        return HTMLResponse(content="<h1>Frontend index.html not found</h1>", status_code=404)
    except Exception as e:
        logger.error(f"Error serving frontend index: {str(e)}")
        logger.error(traceback.format_exc())
        return HTMLResponse(content=f"<h1>Internal Server Error: {str(e)}</h1>", status_code=500)

@app.post("/generate")
async def generate_card(request: ProfileRequest):
    """Processes LinkedIn URLs through the ADK Agent to output styled HTML developer cards."""
    try:
        username = extract_username(request.profile_url)
        logger.info(f"Generating card for username: {username} (URL: {request.profile_url})")
        
        # Prepare the message using ADK types
        msg = types.Content(
            role="user",
            parts=[types.Part(text=f"Generate a dev card for {request.profile_url}")]
        )

        final_text = ""
        try:
            # Run the agent via the ADK Runner using run_async
            # Use the lowercased username as the session_id
            async for event in runner.run_async(
                user_id="default_user",
                session_id=username,
                new_message=msg
            ):
                # Safely handle event streams
                if hasattr(event, "message") and event.message:
                    parts = getattr(event.message, "parts", [])
                    if parts:
                        for part in parts:
                            if hasattr(part, "text") and part.text:
                                final_text += part.text
                    elif hasattr(event.message, "text") and event.message.text:
                        final_text += event.message.text
                
                if hasattr(event, "tool_call") and event.tool_call:
                    logger.info(f"Agent calling tool: {event.tool_call.function_name}")

        except Exception as run_err:
            logger.error(f"Error during ADK runner execution for {username}: {run_err}")
            logger.error(traceback.format_exc())
            return {
                "status": "error",
                "message": "AI Agent execution failed during generation.",
                "detail": str(run_err)
            }

        # Construct the expected card path (must match tools.py logic)
        filename = f"{username}.html"
        card_rel_path = f"/static/cards/{filename}"
        card_abs_path = os.path.join(CARDS_DIR, filename)
        
        # Check if the file was actually saved
        if not os.path.exists(card_abs_path):
             logger.warning(f"Card file not found for {username} at {card_abs_path}")
             return {
                "status": "error",
                "message": "HTML Card failed to save.",
                "detail": f"Agent execution finished, but the card HTML file '{filename}' was not found on disk."
            }

        # Read the generated HTML
        with open(card_abs_path, "r", encoding="utf-8") as f:
            html_content = f.read()

        logger.info(f"Successfully generated and retrieved card for {username}")
        return {
            "status": "success",
            "card_url": card_rel_path,
            "html": html_content,
            "agent_response": final_text
        }

    except Exception as e:
        logger.error(f"Critical error in /generate endpoint: {str(e)}")
        logger.error(traceback.format_exc())
        return {
            "status": "error",
            "message": "An internal server error occurred while generating your card.",
            "detail": str(e)
        }

@app.get("/card/{username}")
async def get_card(username: str):
    """Fallback endpoint for fetching saved cards directly."""
    try:
        filename = f"{username.lower().replace(' ', '_')}.html"
        filepath = os.path.join(CARDS_DIR, filename)
        if not os.path.exists(filepath):
            raise HTTPException(status_code=404, detail="Card not found")
        return FileResponse(filepath)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving card: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
