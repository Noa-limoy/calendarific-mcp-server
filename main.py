import os
import logging
import httpx
from datetime import date, datetime
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

# Load API key from .env
load_dotenv()
CALENDARIFIC_API_KEY = os.getenv("CALENDARIFIC_API_KEY")

logger = logging.getLogger("calendarific")
logger.setLevel(logging.INFO)

mcp = FastMCP(name="CalendarificMCP", description="Get public holidays using the Calendarific API")

# Helper function
async def fetch_calendarific(endpoint: str, params: dict) -> dict:
    base_url = "https://calendarific.com/api/v2"
    params["api_key"] = CALENDARIFIC_API_KEY
    url = f"{base_url}/{endpoint}"
    
    try:
        async with httpx.AsyncClient(verify=False) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        logger.error(f"Error fetching data: {e}")
        return {"error": str(e)}

# Main tool
@mcp.tool()
async def get_public_holidays(country: str, year: int) -> list[str]:
    """Get a list of public holidays for a specific country and year."""
    data = await fetch_calendarific("holidays", {"country": country, "year": year})
    
    if "error" in data:
        return [f"Error: {data['error']}"]

    holidays = data.get("response", {}).get("holidays", [])
    if not holidays:
        return [f"No holidays found for {country} in {year}."]
    
    return [f"{h['date']['iso']}: {h['name']}" for h in holidays]


# Tool to get all supported countries
@mcp.tool()
async def get_supported_countries() -> list[str]:
    """Get a list of countries supported by Calendarific."""
    data = await fetch_calendarific("countries", {})
    
    if "error" in data:
        return [f"Error: {data['error']}"]
    
    countries = data.get("response", {}).get("countries", [])
    if not countries:
        return ["No countries found."]
    
    return [f"{c['iso-3166']} - {c['country_name']}" for c in countries]

# Tool to get all supported languages
@mcp.tool()
async def get_supported_languages() -> list[str]:
    """Get a list of languages supported by Calendarific."""
    data = await fetch_calendarific("languages", {})
    
    if "error" in data:
        return [f"Error: {data['error']}"]
    
    languages = data.get("response", {}).get("languages", [])
    if not languages:
        return ["No languages found."]
    
    return [f"{l['code']} - {l['name']} ({l['nativeName']})" for l in languages]    


# =========================
# NEW TOOL: Next Upcoming Holiday
# =========================
@mcp.tool()
async def get_next_holiday(
    country: str,
    year: int = datetime.now().year,
    holiday_type: str = None
) -> str:
    """Get the next upcoming holiday for a given country. Optionally filter by type."""
    
    params = {"country": country, "year": year}
    if holiday_type:
        params["type"] = holiday_type
    
    data = await fetch_calendarific("holidays", params)
    
    if "error" in data:
        return f"Error: {data['error']}"
    
    holidays = data.get("response", {}).get("holidays", [])
    if not holidays:
        return f"No holidays found for {country} in {year}."
    
    today = date.today()
    
    upcoming = None
    for h in sorted(holidays, key=lambda x: x["date"]["iso"]):
        holiday_date = datetime.fromisoformat(h["date"]["iso"]).date()
        if holiday_date >= today:
            upcoming = h
            break
    
    if not upcoming:
        return f"No upcoming holidays left for {country} in {year}."
    
    desc = f" - {upcoming.get('description','')}" if upcoming.get('description') else ""
    return f"Next holiday in {country} is {upcoming['name']} on {upcoming['date']['iso']}{desc}"

    
# Run the MCP server
if __name__ == "__main__":
    mcp.run(transport=os.environ.get("MCP_TRANSPORT", "stdio"))


