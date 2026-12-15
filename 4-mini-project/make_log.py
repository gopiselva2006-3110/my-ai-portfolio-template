"""Runs 14 offline test inputs through the scoring code and writes test-log.md."""
import io
from datetime import date

import readiness as rd

H = ",".join(rd.REQUIRED_COLUMNS) + "\n"


def run(row):
    try:
        r = rd.score_students(rd.load_csv(io.StringIO(H + row))).iloc[0]
        return f"{r['readiness_score']} {r['band']}; missing: {r['missing_skills'] or 'none'}"
    except rd.DataError as e:
        return f"error: {e}"


def raw(text):
    try:
        rd.load_csv(io.StringIO(text))
        return "loaded"
    except rd.DataError as e:
        return f"error: {e}"


ALL = "Python;SQL;Excel;Power BI;Statistics"
cases = [  # name, actual, expected (worked out by hand)
    ("Normal student", run("S1,CSE,8,70,60,Python;SQL,Data Analyst"), "64.0 Nearly; missing: Excel; Power BI; Statistics"),
    ("All skills, top marks", run(f"S1,CSE,9,90,90,{ALL},Data Analyst"), "92.0 Ready; missing: none"),
    ("Exactly 75 is Ready", run(f"S1,CSE,7.5,62.5,66.67,{ALL},Data Analyst"), "75.0 Ready; missing: none"),
    ("Exactly 55 is Nearly", run("S1,CSE,5,50,50,Python;SQL;Excel;Power BI,Data Analyst"), "56.0 Nearly; missing: Statistics"),
    ("Low scores", run("S1,ECE,5,30,20,C,Embedded Engineer"), "31.0 Not yet; missing: Microcontrollers; Embedded Systems; RTOS; Electronics"),
    ("Different letter case and spaces", run("S1,CSE,8,70,60, python ; sql ,data analyst"), "64.0 Nearly; missing: Excel; Power BI; Statistics"),
    ("EDGE: empty skills", run("S1,CSE,8,70,60,,Data Analyst"), "56.0 Nearly; missing: Python; SQL; Excel; Power BI; Statistics"),
    ("EDGE: unknown role", run("S1,CSE,8,70,60,Python,Astronaut"), "56.0 Nearly; missing: Unknown role"),
    ("CGPA out of range", run("S1,CSE,11,70,60,SQL,Data Analyst"), "error: cgpa must be a number from 0 to 10 (1 bad rows)"),
    ("Text in a score column", run("S1,CSE,8,abc,60,SQL,Data Analyst"), "error: aptitude_score must be a number from 0 to 100 (1 bad rows)"),
    ("Duplicate student_id", run("S1,CSE,8,70,60,SQL,Data Analyst\nS1,CSE,8,70,60,SQL,Data Analyst"), "error: student_id must be unique"),
    ("Empty file", raw(""), "error: The file is empty. Please upload a CSV with student records."),
    ("Wrong file", raw("a,b\n1,2\n"), "error: Wrong file. Missing columns: " + ", ".join(rd.REQUIRED_COLUMNS)),
    ("Headers only", raw(H), "error: The file has headers but no student rows."),
]
lines = ["# Test log", "", f"## Scoring and input tests ({date.today()}, no AI)", "",
         "| # | Input | Expected | Actual | Result |", "|---|---|---|---|---|"]
passed = 0
for i, (name, actual, expected) in enumerate(cases, 1):
    ok = actual == expected
    passed += ok
    lines.append(f"| {i} | {name} | {expected} | {actual} | {'Pass' if ok else 'Fail'} |")
lines += ["", f"**{passed}/{len(cases)} passed.**", "",
          "AI output guards (wrong score regenerated, invalid JSON, long report, owned skill listed as missing,",
          "API error, name/gender independence) are tested with a fake client: `pytest -q`.", "",
          "## Live AI results", "",
          "**Not run yet.** Add your Groq key to `.env`, then run `python run_ai_tests.py`."]
open("test-log.md", "w").write("\n".join(lines) + "\n")
print(f"{passed}/{len(cases)}")
for l in lines:
    if "| Fail |" in l: print(l)
