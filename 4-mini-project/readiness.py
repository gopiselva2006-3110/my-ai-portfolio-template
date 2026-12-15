"""Scoring, validation and Groq calls. No Streamlit code here, so it is easy to test."""
import json
import re
import unicodedata
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = ["student_id", "branch", "cgpa", "aptitude_score",
                    "coding_score", "skills", "target_role"]

# Fixed readiness formula (weights add up to 1.0)
WEIGHTS = {"cgpa": 0.30, "aptitude": 0.20, "coding": 0.30, "skill_match": 0.20}
READY_MIN = 75
NEARLY_MIN = 55

ROLE_SKILLS = {
    "Data Analyst": ["Python", "SQL", "Excel", "Power BI", "Statistics"],
    "Data Scientist": ["Python", "SQL", "Statistics", "Machine Learning", "Pandas"],
    "Software Developer": ["Java", "DSA", "OOP", "SQL", "Git"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "React", "Git"],
    "DevOps Engineer": ["Linux", "Git", "Docker", "AWS", "Python"],
    "Embedded Engineer": ["C", "Microcontrollers", "Embedded Systems", "RTOS", "Electronics"],
    "Design Engineer": ["AutoCAD", "SolidWorks", "GD&T", "ANSYS", "Manufacturing"],
    "QA Engineer": ["Testing", "Selenium", "Java", "SQL", "Git"],
}

RESOURCE_TYPES = ["Online course", "Practice platform", "Mini project",
                  "Documentation", "Book", "Video tutorial"]

PROMPT_DIR = Path(__file__).parent / "prompts"
DEFAULT_MODEL = "openai/gpt-oss-120b"


class DataError(Exception):
    pass


class AIError(Exception):
    pass


def load_csv(file):
    try:
        df = pd.read_csv(file, dtype={"student_id": str})
    except pd.errors.EmptyDataError:
        raise DataError("The file is empty. Please upload a CSV with student records.")
    except (pd.errors.ParserError, UnicodeDecodeError):
        raise DataError("This file could not be read as a CSV.")

    df.columns = df.columns.str.strip().str.lower()
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise DataError(f"Wrong file. Missing columns: {', '.join(missing)}")
    if df.empty:
        raise DataError("The file has headers but no student rows.")

    problems = []
    for col, top in [("cgpa", 10), ("aptitude_score", 100), ("coding_score", 100)]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        bad = ~df[col].between(0, top)
        if bad.any():
            problems.append(f"{col} must be a number from 0 to {top} ({int(bad.sum())} bad rows)")
    for col in ["student_id", "branch", "target_role"]:
        df[col] = df[col].fillna("").astype(str).str.strip()
    if (df["student_id"] == "").any():
        problems.append("student_id must not be blank")
    if df["student_id"].duplicated().any():
        problems.append("student_id must be unique")
    if problems:
        raise DataError("; ".join(problems))
    df["skills"] = df["skills"].fillna("").astype(str)
    return df


def split_skills(text):
    return [s.strip() for s in str(text).split(";") if s.strip()]


def required_for(role):
    """Required skills for a role (case-insensitive), or None if the role is unknown."""
    lookup = {k.lower(): v for k, v in ROLE_SKILLS.items()}
    return lookup.get(str(role).strip().lower())


def missing_skills(skills_text, role):
    required = required_for(role)
    if required is None:
        return None
    have = {s.lower() for s in split_skills(skills_text)}
    return [s for s in required if s.lower() not in have]


def score_students(df):
    out = df.copy()

    def match_pct(row):
        required = required_for(row["target_role"])
        if required is None:
            return 0.0
        missing = missing_skills(row["skills"], row["target_role"])
        return 100 * (len(required) - len(missing)) / len(required)

    out["skill_match"] = out.apply(match_pct, axis=1)
    out["readiness_score"] = (
        WEIGHTS["cgpa"] * out["cgpa"] * 10
        + WEIGHTS["aptitude"] * out["aptitude_score"]
        + WEIGHTS["coding"] * out["coding_score"]
        + WEIGHTS["skill_match"] * out["skill_match"]
    ).round(1)
    out["band"] = "Not yet"
    out.loc[out["readiness_score"] >= NEARLY_MIN, "band"] = "Nearly"
    out.loc[out["readiness_score"] >= READY_MIN, "band"] = "Ready"
    out["role_known"] = out["target_role"].apply(lambda r: required_for(r) is not None)
    out["missing_skills"] = out.apply(
        lambda r: "; ".join(missing_skills(r["skills"], r["target_role"]) or [])
        if r["role_known"] else "Unknown role", axis=1)
    return out


# ---------------- AI ----------------

def build_messages(row, version="v2"):
    """Only the fields the prompt needs: no ID, name, gender, branch or whole CSV."""
    role = row["target_role"]
    payload = {
        "target_role": role,
        "required_skills": required_for(role),
        "student_skills": split_skills(row["skills"]),
        "readiness_score": float(row["readiness_score"]),
        "readiness_band": row["band"],
        "allowed_resource_types": RESOURCE_TYPES,
    }
    system = (PROMPT_DIR / f"system_{version}.txt").read_text(encoding="utf-8")
    return [{"role": "system", "content": system},
            {"role": "user", "content": json.dumps(payload)}]


def _numbers_in(text):
    # Remove skill names that contain digits before looking for scores
    for skills in ROLE_SKILLS.values():
        for s in skills:
            if any(c.isdigit() for c in s):
                text = text.replace(s, "")
    text = re.sub(r"/\s*100\b|\bout of 100\b", "", text)
    return [float(n) for n in re.findall(r"\d+(?:\.\d+)?", text)]


def validate(raw, row):
    """Return the parsed AI output, or raise AIError explaining why it was rejected."""
    try:
        # NFKC turns non-breaking spaces in model output into normal spaces
        data = json.loads(unicodedata.normalize("NFKC", raw))
        report = data["report"].strip()
        path = data["learning_path"]
        ai_missing = {s.strip().lower() for s in data["missing_skills"]}
    except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
        raise AIError("Output was not valid JSON in the expected shape.")

    role = row["target_role"]
    required = required_for(role)
    expected = missing_skills(row["skills"], role)

    if ai_missing != {s.lower() for s in expected}:
        raise AIError("Missing skills did not match the pandas/Python comparison.")
    if not report:
        raise AIError("Report was empty.")
    if len(report.split()) > 120:
        raise AIError("Report was longer than 120 words.")

    if not isinstance(path, list) or len(path) != 3:
        raise AIError("Learning path did not have exactly 3 steps.")
    allowed = {s.lower() for s in (expected or required)}
    if 0 < len(expected) < 3:  # fill the remaining steps with role skills
        allowed = {s.lower() for s in required}
    for i, step in enumerate(path, 1):
        if not isinstance(step, dict) or set(step) != {"step", "skill", "resource_type"}:
            raise AIError("A learning step had wrong keys.")
        if step["step"] != i:
            raise AIError("Learning steps were not numbered 1 to 3.")
        if str(step["skill"]).lower() not in allowed:
            raise AIError(f"Learning path suggested an unexpected skill: {step['skill']}")
        if step["resource_type"] not in RESOURCE_TYPES:
            raise AIError("Unknown resource_type in learning path.")
    used = {str(s["skill"]).lower() for s in path}
    if not {s.lower() for s in expected[:3]} <= used:
        raise AIError("Learning path skipped a missing skill.")

    # Critical rule: the AI may repeat the computed score but never state another number
    text = report + " " + " ".join(str(s["skill"]) for s in path)
    score = float(row["readiness_score"])
    if any(abs(n - score) > 1e-9 for n in _numbers_in(text)):
        raise AIError("Report contained a number that differs from the computed score.")
    return data


def generate_report(client, row, model=DEFAULT_MODEL, version="v2", attempts=3):
    """Call Groq, validate, and regenerate when the output breaks a rule."""
    if required_for(row["target_role"]) is None:
        raise AIError(f"Unknown target role '{row['target_role']}'. "
                      f"Supported roles: {', '.join(ROLE_SKILLS)}.")
    messages = build_messages(row, version)
    last = "No response."
    for attempt in range(1, attempts + 1):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.3,
                response_format={"type": "json_object"},
            )
            raw = response.choices[0].message.content or ""
            data = validate(raw, row)
            data["missing_skills"] = missing_skills(row["skills"], row["target_role"])
            data["attempts"] = attempt
            return data
        except AIError as e:
            last = str(e)
        except Exception as e:  # network, auth, rate limit, model errors
            last = f"Groq API error: {type(e).__name__}: {e}"
            if type(e).__name__ in ("AuthenticationError", "NotFoundError", "PermissionDeniedError"):
                break
    raise AIError(f"Could not get a valid report. Last problem: {last}")
