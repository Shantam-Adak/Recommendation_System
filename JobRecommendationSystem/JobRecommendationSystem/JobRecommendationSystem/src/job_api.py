import json
from typing import List, Dict, Any

from src.helper import ask_mistral

__all__ = ["fetch_linkedin_jobs", "fetch_naukri_jobs"]


def _parse_jobs_json(response_text: str) -> List[Dict[str, Any]]:
    if not response_text:
        return []

    cleaned = response_text.strip()
    if not cleaned:
        return []

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        # Attempt to extract JSON array or object from the text
        start = cleaned.find("[")
        if start != -1:
            try:
                parsed = json.loads(cleaned[start:])
            except json.JSONDecodeError:
                return []
        else:
            return []

    if isinstance(parsed, list):
        return parsed
    if isinstance(parsed, dict) and isinstance(parsed.get("jobs"), list):
        return parsed["jobs"]
    return []


def _generate_jobs(search_query: str, platform: str, rows: int) -> List[Dict[str, Any]]:
    prompt = (
        f"You are a job recommendation engine. Based on these skills and keywords: {search_query}, "
        f"return a JSON array of up to {rows} job objects with fields title, company, location, and link. "
        f"Do not include any additional text outside the JSON array. "
    )
    if platform.lower() == "naukri":
        prompt += "Tailor the jobs for the Indian market and present them like Naukri job recommendations. "
    else:
        prompt += "Present them like LinkedIn-style job recommendations. "

    response = ask_mistral(prompt, max_tokens=500)
    return _parse_jobs_json(response)


def fetch_linkedin_jobs(search_query: str, location: str = "india", rows: int = 60) -> List[Dict[str, Any]]:
    return _generate_jobs(search_query, platform="LinkedIn", rows=rows)


def fetch_naukri_jobs(search_query: str, location: str = "india", rows: int = 60) -> List[Dict[str, Any]]:
    return _generate_jobs(search_query, platform="Naukri", rows=rows)
