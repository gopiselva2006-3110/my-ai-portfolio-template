# 2-ai-coding
# 2-ai-coding

## Code the AI wrote
The AI wrote the full Placement Readiness Analyzer: the scoring, the skill-gap check, the Streamlit app, the sample data and the tests. The code is in the [4-mini-project](../4-mini-project/) folder. The main scoring function in `readiness.py` is:

```python
out["readiness_score"] = (
    WEIGHTS["cgpa"] * out["cgpa"] * 10
    + WEIGHTS["aptitude"] * out["aptitude_score"]
    + WEIGHTS["coding"] * out["coding_score"]
    + WEIGHTS["skill_match"] * out["skill_match"]
).round(1)
```

What I did with it: I ran the 14 scoring tests and 10 live AI tests, and checked the results against the assignment rules.

## A bug I found and fixed
**Bug:** the AI's `.gitignore` did not include the `.venv` folder.

**How I found it:** before pushing to GitHub I ran `git status` and checked the file list.

**Why it mattered:** `.venv` holds thousands of library files, and committing it would have filled the repository with files that do not belong there.

**Fix:** I added `.venv/` to `.gitignore`, ran `git status` again to confirm it no longer appeared, and then pushed.

## Another problem I found
In the live AI tests, one prompt version failed on a student with no skills (S007). The AI's learning path was valid, but the checker only accepted the first three missing skills in order. The checker was too strict. I recorded this in the test log.

**Lesson:** AI-written code can be wrong even when the tests pass, so I check it myself.