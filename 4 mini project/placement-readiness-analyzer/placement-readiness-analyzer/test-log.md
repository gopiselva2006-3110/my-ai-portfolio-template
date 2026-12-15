# Test log

## Scoring and input tests (2026-12-15, no AI)

| # | Input | Expected | Actual | Result |
|---|---|---|---|---|
| 1 | Normal student | 64.0 Nearly; missing: Excel; Power BI; Statistics | 64.0 Nearly; missing: Excel; Power BI; Statistics | Pass |
| 2 | All skills, top marks | 92.0 Ready; missing: none | 92.0 Ready; missing: none | Pass |
| 3 | Exactly 75 is Ready | 75.0 Ready; missing: none | 75.0 Ready; missing: none | Pass |
| 4 | Exactly 55 is Nearly | 56.0 Nearly; missing: Statistics | 56.0 Nearly; missing: Statistics | Pass |
| 5 | Low scores | 31.0 Not yet; missing: Microcontrollers; Embedded Systems; RTOS; Electronics | 31.0 Not yet; missing: Microcontrollers; Embedded Systems; RTOS; Electronics | Pass |
| 6 | Different letter case and spaces | 64.0 Nearly; missing: Excel; Power BI; Statistics | 64.0 Nearly; missing: Excel; Power BI; Statistics | Pass |
| 7 | EDGE: empty skills | 56.0 Nearly; missing: Python; SQL; Excel; Power BI; Statistics | 56.0 Nearly; missing: Python; SQL; Excel; Power BI; Statistics | Pass |
| 8 | EDGE: unknown role | 56.0 Nearly; missing: Unknown role | 56.0 Nearly; missing: Unknown role | Pass |
| 9 | CGPA out of range | error: cgpa must be a number from 0 to 10 (1 bad rows) | error: cgpa must be a number from 0 to 10 (1 bad rows) | Pass |
| 10 | Text in a score column | error: aptitude_score must be a number from 0 to 100 (1 bad rows) | error: aptitude_score must be a number from 0 to 100 (1 bad rows) | Pass |
| 11 | Duplicate student_id | error: student_id must be unique | error: student_id must be unique | Pass |
| 12 | Empty file | error: The file is empty. Please upload a CSV with student records. | error: The file is empty. Please upload a CSV with student records. | Pass |
| 13 | Wrong file | error: Wrong file. Missing columns: student_id, branch, cgpa, aptitude_score, coding_score, skills, target_role | error: Wrong file. Missing columns: student_id, branch, cgpa, aptitude_score, coding_score, skills, target_role | Pass |
| 14 | Headers only | error: The file has headers but no student rows. | error: The file has headers but no student rows. | Pass |

**14/14 passed.**

AI output guards (wrong score regenerated, invalid JSON, long report, owned skill listed as missing,
API error, name/gender independence) are tested with a fake client: `pytest -q`.

## Live AI results (2026-12-15, model openai/gpt-oss-120b)

Pass = valid on the FIRST attempt (unknown role: rejected without an API call).

| # | Student | Role | v1 | v2 |
|---|---|---|---|---|
| 1 | S001 | Software Developer | Pass | Pass |
| 2 | S002 | Design Engineer | Pass | Pass |
| 3 | S003 | QA Engineer | Pass | Pass |
| 4 | S004 | Design Engineer | Pass | Pass |
| 5 | S005 | QA Engineer | Pass | Fail (Learning path suggested an unexpected skill: Advanced Selenium techniques) |
| 6 | S007 | Embedded Engineer | Pass | Fail (Learning path skipped a missing skill.) |
| 7 | S008 | Embedded Engineer | Pass | Pass |
| 8 | S010 | Design Engineer | Pass | Pass |
| 9 | S012 | Game Designer | Pass | Pass |
| 10 | S020 | Data Analyst | Pass | Pass |

**v1: 10/10, v2: 8/10.** On this run the change made results worse.
