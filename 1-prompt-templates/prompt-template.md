# Prompt 01: Placement readiness feedback

**Task:** Get the AI to assess a student's placement readiness and suggest improvements

## Weak prompt (before)
```
Am I ready for placements?
```

## Improved prompt (after)
```
ROLE: You are a campus placement mentor.
TASK: Assess my placement readiness and tell me what to improve.
CONTEXT: I am a student with CGPA 7.2, basic Python and SQL, 2 projects, no internship, average aptitude and communication. Target role: junior software developer.
INSTRUCTIONS / CONSTRAINTS: Use only the details given. Do not invent facts. Give a readiness score out of 100 and explain it. List 3 strengths, 3 gaps and a 4-week plan. Do not guarantee a job.
FORMAT / AUDIENCE / TONE: Headings and short bullets, for a final-year student, honest and encouraging, under 250 words.
```

## Scores (1 to 5)
| Tool | Version | Relevance | Format | Tone | Accuracy |
|------|---------|-----------|--------|------|----------|
| ChatGPT | before | 2 | 3 | 3 | 3 |
| ChatGPT | after | 5 | 4 | 4 | 4 |
| Gemini | before | 3 | 4 | 4 | 3 |
| Gemini | after | 5 | 5 | 4 | 4 |
| Claude | before | 4 | 3 | 4 | 4 |
| Claude | after | 4 | 5 | 4 | 4 |
| Copilot | before | 4 | 4 | 4 | 4 |
| Copilot | after | 3 | 4 | 5 | 4 |

## Failure observed
The weak prompt gave no student details. Gemini gave a general checklist, and Copilot asked for more information before it could assess me.

## Change made
Added a role, task, student profile, constraints (no invented facts, no job guarantee) and format (headings, short bullets, under 250 words).

## Result after change
Improved 

## Honest conclusion
## Honest conclusion
The improved prompt worked better than the weak one in the results I could compare. Giving a role, background details, limits and a format led to answers that were more specific, organised and useful. However, the AI tools still made some assumptions, and their readiness scores are only estimates, so the advice should be checked. My testing was not complete or fully controlled for all four tools, so I cannot say which tool is best or that the same results would occur every time.
