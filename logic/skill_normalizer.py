"""
Turns messy skill names typed by different users into one consistent name.
Example: "reactjs", "React.js", "React " all become "React".
"""

# Map of "alias" -> "canonical name"
# Add more aliases here any time you notice duplicates in the database.
SKILL_ALIASES = {
    "react": "React",
    "reactjs": "React",
    "react.js": "React",
    "python": "Python",
    "python3": "Python",
    "js": "JavaScript",
    "javascript": "JavaScript",
    "node": "Node.js",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "html": "HTML",
    "html5": "HTML",
    "css": "CSS",
    "css3": "CSS",
    "ml": "Machine Learning",
    "machine learning": "Machine Learning",
    "ai": "Artificial Intelligence",
    "artificial intelligence": "Artificial Intelligence",
    "flask": "Flask",
    "django": "Django",
    "sql": "SQL",
    "sqlite": "SQLite",
    "mysql": "MySQL",
    "ui": "UI/UX",
    "ux": "UI/UX",
    "ui/ux": "UI/UX",
    "uiux": "UI/UX",
    "frontend": "Frontend",
    "front-end": "Frontend",
    "front end": "Frontend",
    "backend": "Backend",
    "back-end": "Backend",
    "back end": "Backend",
    "data science": "Data Science",
    "datascience": "Data Science",
    "java": "Java",
    "c++": "C++",
    "cpp": "C++",
    "c": "C",
    "figma": "Figma",
    "android": "Android Development",
    "android development": "Android Development",
}


def normalize_skill(raw_name: str) -> str:
    """Return the canonical skill name for any raw text a user typed."""
    if not raw_name:
        return ""
    key = raw_name.strip().lower()
    if key in SKILL_ALIASES:
        return SKILL_ALIASES[key]
    # Not in our alias table: just clean it up (Title Case) and use as-is.
    return raw_name.strip().title()
