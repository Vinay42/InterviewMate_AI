import json
import re
from google import genai
from app.config.settings import Settings
from app.utils.exceptions import AppException

_client = None


def _gemini_client():
    global _client
    if not Settings.GOOGLE_API_KEY:
        raise AppException("GOOGLE_API_KEY not configured", 500)
    if _client is None:
        _client = genai.Client(api_key=Settings.GOOGLE_API_KEY)
    return _client


def _extract_json(raw_text):
    cleaned = raw_text.strip()
    cleaned = cleaned.replace("```json", "").replace("```", "").strip()
    try:
        match = re.search(r"(\[.*\]|\{.*\})", cleaned, re.DOTALL)
        body = match.group(1) if match else cleaned
        return json.loads(body)
    except Exception as exc:
        raise AppException("Gemini returned non-JSON content", 502) from exc


def generate_questions(prompt):
    response = _gemini_client().models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return _extract_json(response.text)


def generate_feedback(prompt):
    response = _gemini_client().models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return _extract_json(response.text)
