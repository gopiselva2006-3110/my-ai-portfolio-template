# Prompts
- `system_v1.txt`: baseline
- `system_v2.txt`: used by the app. The ONE change: ban every number except the readiness score.
- User message: JSON built in `readiness.build_messages()` with target_role, required_skills,
  student_skills, readiness_score, readiness_band and allowed_resource_types.
