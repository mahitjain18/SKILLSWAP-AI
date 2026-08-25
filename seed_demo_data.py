"""
Run this once (after init_db) to populate the database with sample users
so the Discover / Match Results / Team Analysis / SkillSwap pages have
something to show during your demo.

Usage:
    python seed_demo_data.py
"""

from werkzeug.security import generate_password_hash
from models.db import init_db, execute, query
from logic.skill_normalizer import normalize_skill

DEMO_PASSWORD = "password123"

DEMO_USERS = [
    {
        "name": "Ananya Rao",
        "email": "ananya@example.com",
        "college": "RV College of Engineering",
        "branch": "CSE",
        "bio": "Frontend dev who loves clean UI and hackathons.",
        "experience": "2 years, 5 hackathons",
        "availability": "Weekends, Evenings",
        "have": [("Frontend", "Advanced"), ("React", "Advanced"), ("UI/UX", "Intermediate")],
        "can_teach": ["React", "UI/UX"],
        "want_to_learn": ["Python", "Machine Learning"],
    },
    {
        "name": "Rahul Mehta",
        "email": "rahul@example.com",
        "college": "PES University",
        "branch": "AI/ML",
        "bio": "Backend + AI enthusiast, building ML side-projects.",
        "experience": "1 year, 2 ML projects",
        "availability": "Weekday evenings",
        "have": [("Python", "Advanced"), ("Machine Learning", "Intermediate"), ("Flask", "Intermediate")],
        "can_teach": ["Python", "Machine Learning"],
        "want_to_learn": ["React", "UI/UX"],
    },
    {
        "name": "Sneha Iyer",
        "email": "sneha@example.com",
        "college": "BMS College",
        "branch": "ISE",
        "bio": "Data science student, loves clean datasets and clear charts.",
        "experience": "1 year",
        "availability": "Weekends",
        "have": [("Data Science", "Intermediate"), ("Python", "Intermediate"), ("SQL", "Intermediate")],
        "can_teach": ["SQL", "Data Science"],
        "want_to_learn": ["Frontend", "React"],
    },
    {
        "name": "Karthik Nair",
        "email": "karthik@example.com",
        "college": "MSRIT",
        "branch": "CSE",
        "bio": "Backend engineer, Flask and databases.",
        "experience": "1.5 years",
        "availability": "Flexible",
        "have": [("Backend", "Advanced"), ("Flask", "Advanced"), ("SQL", "Advanced")],
        "can_teach": ["Flask", "Backend"],
        "want_to_learn": ["Machine Learning", "UI/UX"],
    },
    {
        "name": "Priya Sharma",
        "email": "priya@example.com",
        "college": "IIIT Bangalore",
        "branch": "AI/ML",
        "bio": "UI/UX designer who also codes React front-ends.",
        "experience": "2 years, Figma + React",
        "availability": "Weekends",
        "have": [("UI/UX", "Advanced"), ("Figma", "Advanced"), ("React", "Intermediate")],
        "can_teach": ["UI/UX", "Figma"],
        "want_to_learn": ["Python", "Backend"],
    },
]


def get_or_create_skill_id(name):
    normalized = normalize_skill(name)
    existing = query("SELECT id FROM skills WHERE name = ?", (normalized,), one=True)
    if existing:
        return existing["id"]
    return execute("INSERT INTO skills (name) VALUES (?)", (normalized,))


def seed():
    init_db()
    for u in DEMO_USERS:
        existing = query("SELECT id FROM users WHERE email = ?", (u["email"],), one=True)
        if existing:
            print(f"Skipping {u['name']} (already exists)")
            continue

        user_id = execute(
            """INSERT INTO users (name, email, password_hash, college, branch,
                                    bio, experience, availability)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                u["name"], u["email"], generate_password_hash(DEMO_PASSWORD),
                u["college"], u["branch"], u["bio"], u["experience"], u["availability"],
            ),
        )

        for skill_name, level in u["have"]:
            skill_id = get_or_create_skill_id(skill_name)
            execute(
                "INSERT INTO user_skills (user_id, skill_id, level, type) VALUES (?,?,?,?)",
                (user_id, skill_id, level, "have"),
            )
        for skill_name in u["can_teach"]:
            skill_id = get_or_create_skill_id(skill_name)
            execute(
                "INSERT INTO user_skills (user_id, skill_id, level, type) VALUES (?,?,?,?)",
                (user_id, skill_id, "Advanced", "can_teach"),
            )
        for skill_name in u["want_to_learn"]:
            skill_id = get_or_create_skill_id(skill_name)
            execute(
                "INSERT INTO user_skills (user_id, skill_id, level, type) VALUES (?,?,?,?)",
                (user_id, skill_id, "Beginner", "want_to_learn"),
            )

        print(f"Created {u['name']} ({u['email']})")

    print("\nDone! All demo accounts use the password:", DEMO_PASSWORD)


if __name__ == "__main__":
    seed()
