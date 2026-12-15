"""Live Groq tests on 10 inputs for prompt v1 and v2. Writes results to test-log.md."""
import os
import re
import time
from datetime import date

from dotenv import load_dotenv
from groq import Groq

import readiness as rd

load_dotenv()
if not os.getenv("GROQ_API_KEY"):
    raise SystemExit("Set GROQ_API_KEY in .env first.")
client = Groq(timeout=30)
model = os.getenv("GROQ_MODEL", rd.DEFAULT_MODEL)
df = rd.score_students(rd.load_csv("data/student_skills.csv"))
ids = ["S001", "S002", "S003", "S004", "S005", "S007", "S008", "S010", "S012", "S020"]

lines = [f"## Live AI results ({date.today()}, model {model})", "",
         "Pass = valid on the FIRST attempt (unknown role: rejected without an API call).", "",
         "| # | Student | Role | v1 | v2 |", "|---|---|---|---|---|"]
totals = {"v1": 0, "v2": 0}
for n, sid in enumerate(ids, 1):
    row = df[df["student_id"] == sid].iloc[0]
    cells = []
    for version in ("v1", "v2"):
        try:
            rd.generate_report(client, row, model, version, attempts=1)
            ok, note = True, ""
        except rd.AIError as e:
            ok = not row["role_known"] and "Unknown target role" in str(e)
            note = "" if ok else " (" + str(e).split("Last problem: ")[-1][:100].replace("|", "/") + ")"
        totals[version] += ok
        cells.append(("Pass" if ok else "Fail") + note)
        time.sleep(8)  # stay within free-tier rate limits
    lines.append(f"| {n} | {sid} | {row['target_role']} | {cells[0]} | {cells[1]} |")
    print(lines[-1])

diff = totals["v2"] - totals["v1"]
verdict = "helped" if diff > 0 else "made results worse" if diff < 0 else "made no measurable difference"
lines += ["", f"**v1: {totals['v1']}/10, v2: {totals['v2']}/10.** On this run the change {verdict}.", ""]

old = open("test-log.md", encoding="utf-8").read()
old = re.split(r"\n## Live AI results", old)[0].rstrip()
open("test-log.md", "w", encoding="utf-8").write(old + "\n\n" + "\n".join(lines))
