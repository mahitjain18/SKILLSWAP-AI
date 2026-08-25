"""
A simple, explainable "AI" parser.

It does NOT use machine learning. It scans the sentence the user typed for
known skill keywords and simple experience phrases, and turns that into
structured data. This is intentionally simple so it:
  - needs no API key / no cost / no internet connection
  - is 100% explainable to hackathon judges
  - can be swapped for a real LLM API call later without touching
    any other part of the app (just replace the body of parse_request)
"""

import re
from logic.skill_normalizer import normalize_skill

# Keywords we know how to recognize. Extend this list any time.
KNOWN_SKILLS = [
    "python", "javascript", "js", "react", "reactjs", "node", "nodejs",
    "html", "css", "flask", "django", "sql", "sqlite", "mysql",
    "machine learning", "ml", "ai", "artificial intelligence",
    "data science", "frontend", "backend", "ui", "ux", "ui/ux",
    "java", "c++", "figma", "android", "android development",
]

# Sorted longest-first so "machine learning" matches before "ml" etc.
KNOWN_SKILLS_SORTED = sorted(KNOWN_SKILLS, key=len, reverse=True)

LEVEL_WORDS = {
    "beginner": ["beginner", "just started", "new to", "learning"],
    "intermediate": ["intermediate", "one year", "1 year", "some experience",
                      "built", "worked on"],
    "advanced": ["advanced", "expert", "years of experience", "professional"],
}


def extract_skills(text: str):
    """Find every known skill keyword mentioned in free text.
    Returns a list of normalized skill names (duplicates removed).
    """
    text_lower = text.lower()
    found = []
    for keyword in KNOWN_SKILLS_SORTED:
        # \b = word boundary, so "js" doesn't match inside "objects"
        pattern = r"\b" + re.escape(keyword) + r"\b"
        if re.search(pattern, text_lower):
            normalized = normalize_skill(keyword)
            if normalized not in found:
                found.append(normalized)
    return found


def guess_level(text: str) -> str:
    """Very simple heuristic: look for phrases that suggest a skill level."""
    text_lower = text.lower()
    for level, phrases in LEVEL_WORDS.items():
        for phrase in phrases:
            if phrase in text_lower:
                return level.capitalize()
    return "Intermediate"  # reasonable default


def parse_request(text: str):
    """
    Main entry point used by the Discover page and by profile skill entry.

    Example input:
      "I need someone who knows frontend and can help with my AI project."

    Returns:
      {
        "skills": ["Frontend", "Artificial Intelligence"],
        "level": "Intermediate",
        "raw_text": "...original text..."
      }
    """
    skills = extract_skills(text)
    level = guess_level(text)
    return {
        "skills": skills,
        "level": level,
        "raw_text": text,
    }
