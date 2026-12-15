"""Creates the synthetic sample dataset (fixed seed, no real people)."""
import random

import pandas as pd

from readiness import ROLE_SKILLS

random.seed(42)
BRANCH_ROLES = {
    "CSE": ["Software Developer", "Data Analyst", "Data Scientist", "Web Developer", "DevOps Engineer", "QA Engineer"],
    "IT": ["Software Developer", "Web Developer", "Data Analyst", "QA Engineer"],
    "ECE": ["Embedded Engineer", "Software Developer"],
    "EEE": ["Embedded Engineer", "Data Analyst"],
    "MECH": ["Design Engineer", "Data Analyst"],
}
rows = []
for i in range(1, 61):
    branch = random.choice(list(BRANCH_ROLES))
    role = random.choice(BRANCH_ROLES[branch])
    ability = random.random()
    skills = [s for s in ROLE_SKILLS[role] if random.random() < 0.25 + 0.6 * ability]
    score = lambda: max(0, min(100, round(35 + 55 * ability + random.gauss(0, 9))))
    rows.append({
        "student_id": f"S{i:03d}", "branch": branch,
        "cgpa": round(max(5, min(9.9, 5.5 + 4 * ability + random.gauss(0, 0.4))), 2),
        "aptitude_score": score(), "coding_score": score(),
        "skills": ";".join(skills), "target_role": role,
    })
rows[6]["skills"] = ""                      # edge case: empty skills
rows[11]["target_role"] = "Game Designer"   # edge case: unknown role
pd.DataFrame(rows).to_csv("data/student_skills.csv", index=False)
