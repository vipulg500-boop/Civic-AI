import anthropic
import json
import os
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

DEPARTMENT_MAP = {
    "Waste":       "BBMP Solid Waste Management",
    "Road":        "BBMP Roads & Infrastructure",
    "Water":       "BWSSB Water Supply Board",
    "Pollution":   "Karnataka State Pollution Control Board",
    "Noise":       "Bruhat Bengaluru Mahanagara Palike",
    "Electricity": "BESCOM Electricity Supply",
    "Drainage":    "BBMP Storm Water Drain",
    "Other":       "Municipal Corporation General",
}

SYSTEM_PROMPT = """You are CivicAI, an expert civic complaint classification system for Bangalore, India.

Analyze the complaint and return ONLY a valid JSON object with these exact fields:
{
  "category": "<one of: Waste|Road|Water|Pollution|Noise|Electricity|Drainage|Other>",
  "severity": "<one of: High|Medium|Low>",
  "awareness": "<2-3 sentence explanation of why this issue matters to the community and health/safety impact>",
  "action_steps": "<2-3 actionable steps for the citizen, including specific helpline numbers for Bangalore>"
}

Severity guide:
- High: immediate health/safety risk, accidents, contamination, no basic service
- Medium: quality-of-life impact, inconvenience affecting many people
- Low: minor nuisance, aesthetic issues

Return ONLY the JSON. No markdown, no explanation, no backticks."""

def classify_complaint(description: str, location: str) -> dict:
    """Call Claude API to classify a civic complaint."""
    try:
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=600,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": f"Complaint: {description}\nLocation: {location}"
                }
            ]
        )

        raw = message.content[0].text.strip()
        # Strip any accidental markdown fences
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        result = json.loads(raw)

        category = result.get("category", "Other")
        department = DEPARTMENT_MAP.get(category, DEPARTMENT_MAP["Other"])

        return {
            "category":     category,
            "department":   department,
            "severity":     result.get("severity", "Medium"),
            "awareness":    result.get("awareness", ""),
            "action_steps": result.get("action_steps", ""),
            "alert_sent":   "Yes",
        }

    except Exception as e:
        print(f"AI classification error: {e}")
        return {
            "category":     "Other",
            "department":   DEPARTMENT_MAP["Other"],
            "severity":     "Medium",
            "awareness":    "Your complaint has been logged and will be reviewed by the relevant department.",
            "action_steps": "Contact BBMP helpline at 080-22221188 for immediate assistance.",
            "alert_sent":   "No",
        }