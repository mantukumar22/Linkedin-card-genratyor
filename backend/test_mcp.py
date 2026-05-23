import asyncio
import os
from dotenv import load_dotenv
from linkedin_tools import scrape_linkedin, analyze_profile, generate_card_html

load_dotenv()

async def test():
    profile_url = 'https://linkedin.com/in/williamhgates'
    print(f"--- Testing scrape_linkedin for {profile_url} ---")
    
    try:
        data = scrape_linkedin(profile_url)
        if isinstance(data, dict) and 'error' in data:
            print(f"FAILURE: scrape_linkedin: {data['error']}")
            return
        print("SUCCESS: Data fetched.")
    except Exception as e:
        print(f"FAILURE: scrape_linkedin exception: {str(e)}")
        return

    print("--- Testing analyze_profile ---")
    try:
        analysis = analyze_profile(data)
        if isinstance(analysis, dict) and 'error' in analysis:
            print(f"FAILURE: analyze_profile: {analysis['error']}")
            return
        print("SUCCESS: Analysis complete.")
    except Exception as e:
        print(f"FAILURE: analyze_profile exception: {str(e)}")
        return

    print("--- Testing generate_card_html ---")
    try:
        html = generate_card_html(profile_url, data, analysis)
        print("SUCCESS: HTML generated.")
    except Exception as e:
        print(f"FAILURE: generate_card_html: {str(e)}")
        return

    print("\n--- Final Results ---")
    print(f"Theme: {analysis.get('card_theme')}")
    print(f"Vibe: {analysis.get('career_vibe')}")

if __name__ == "__main__":
    asyncio.run(test())
