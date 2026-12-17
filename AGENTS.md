# Coding Agent Rules

- Keep code simple, readable, and suitable for a student to explain line by line.
- Write comments in plain English and only when they clarify non-obvious behavior.
- Never put API keys, passwords, or other secrets in source code, examples, screenshots, logs, or commits. Read local secrets from `.env` and deployed secrets from the hosting platform's secret configuration.
- Ask before adding packages. Use only the fixed technology and dependencies already approved in the project SRS unless the user approves an addition.
- Change only the files named in the current task or coding prompt. If another file must change, explain why and ask first.
- Read the existing code and preserve unrelated work. Do not overwrite or revert changes that are outside the requested scope.
- Use parameterized SQL for all data values. Validate user and model-generated input before saving or returning it.
- Keep Streamlit UI, shared backend logic, AI integration, database access, RAG, and API routes in their designated modules.
- Report errors clearly. Do not hide failures, return fake success, or expose secrets or raw internal tracebacks to users.
- Do not use real personal data. Use public, instructor-approved, or synthetic study materials and test data only.
- After changes, run the smallest relevant test or manual check and report exactly what was tested and what remains unverified.
