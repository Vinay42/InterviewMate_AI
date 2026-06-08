def question_prompt(role, experience, tech_stack, interview_type, toughness, count, resume_context=""):
    return f"""
You are an expert interviewer.
Generate exactly {count} interview questions for:
- Role: {role}
- Experience Level: {experience}
- Interview Type: {interview_type}
- Tech Stack: {', '.join(tech_stack)}
- Toughness: {toughness}

Resume context (if provided):
{resume_context or 'N/A'}

Rules:
- Mix conceptual and practical questions.
- Keep language concise and voice-friendly.
- Return JSON array string only.
"""


def feedback_prompt(transcript):
    return f"""
Evaluate this interview transcript and return strict JSON with keys:
overallScore, technicalScore, communicationScore, confidenceScore,
strengths (array), weaknesses (array), suggestions (array).
Scores must be 0-100 integers.
Transcript:
{transcript}
"""
