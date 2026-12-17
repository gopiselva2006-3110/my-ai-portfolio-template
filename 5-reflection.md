# Reflection

## What AI did well
- It wrote the whole app quickly: the scoring in pandas, the skill-gap check, the Streamlit screens, the sample data and the tests.
- The Groq reports were short and encouraging, and they used only the score that pandas computed.
- It explained the Git, VS Code and Streamlit deployment steps one at a time, so I could finish the deployment myself.


## Where AI failed
- The checker it wrote was too strict. It rejected a valid learning path for a student with no skills (S007) because it only accepted the first three missing skills, not any three.
- In one test the AI made up a skill name that is not in the role's list ("Advanced Selenium techniques").
- Its suggested prompt improvement did not help. The first prompt passed 10 of 10 tests and the second passed only 8 of 10.
- It forgot to put the .venv folder in .gitignore. I noticed this before pushing, so it did not reach GitHub.


## What I will do differently
- Read and test the code the AI writes, not only the app screen, and check it against the assignment.
- Check .gitignore and run git status before every commit.
- Keep my API key out of screenshots and chats, and replace a key at once if it is shown.
- Treat a prompt change as an experiment, test it on the same inputs, and report the result honestly even when it does not help.