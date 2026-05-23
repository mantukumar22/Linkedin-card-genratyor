import os
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools import FunctionTool
from linkedin_tools import scrape_linkedin, analyze_profile, generate_card_html, save_card

# Safe .env loading — must happen before os.getenv()
_env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
if os.path.exists(_env_path):
    load_dotenv(_env_path)

# Read model from environment — change GEMINI_MODEL in .env to switch models
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

linkedin_card_agent = Agent(
    name="linkedin_card_agent",
    model=GEMINI_MODEL,
    description="LinkedIn profile analyst and dev card generator",
    instruction="""You are a LinkedIn profile analyst and dev card generator.
    When a user gives you a LinkedIn profile URL, you ALWAYS follow this
    exact sequence:
    1. Call scrape_linkedin with the profile URL
    2. Call analyze_profile with the result from step 1
    3. Call generate_card_html with the profile_url, result from step 1, and result from step 2
    4. Call save_card with the username and result from step 3
    Never skip any step. Be enthusiastic about the person's career.
    If profile is private or doesn't exist, say so clearly.""",
    tools=[
        FunctionTool(scrape_linkedin),
        FunctionTool(analyze_profile),
        FunctionTool(generate_card_html),
        FunctionTool(save_card),
    ]
)
