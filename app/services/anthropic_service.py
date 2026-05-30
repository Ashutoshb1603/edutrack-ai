import json
import re
import anthropic
from app.config import settings

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

# In-memory chat history per user session (keyed by user_id)
_chat_histories: dict[int, list[dict]] = {}


def evaluate_assignment(assignment_title: str, assignment_description: str, submission_text: str) -> dict:
    """Send student submission to Claude for grading. Returns score and feedback."""
    prompt = f"""You are an experienced university professor evaluating a student assignment.

Assignment Title: {assignment_title}
Assignment Description: {assignment_description}

Student Submission:
{submission_text}

Evaluate this submission fairly and respond ONLY with valid JSON in this exact format:
{{
  "score": <number from 0 to 10>,
  "feedback": "<concise constructive feedback in 2-3 sentences>"
}}

Be fair, encourage improvement, and highlight both strengths and areas to work on."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = message.content[0].text.strip()

    # Extract JSON even if Claude wraps it in markdown
    json_match = re.search(r'\{.*\}', raw, re.DOTALL)
    if json_match:
        data = json.loads(json_match.group())
        return {"score": float(data.get("score", 0)), "feedback": data.get("feedback", "")}

    return {"score": 0.0, "feedback": "Unable to evaluate submission at this time."}


def chat_with_tutor(user_id: int, user_message: str) -> str:
    """Chat with Claude acting as an AI tutor. Maintains per-user conversation history."""
    if user_id not in _chat_histories:
        _chat_histories[user_id] = []

    history = _chat_histories[user_id]
    history.append({"role": "user", "content": user_message})

    system_prompt = """You are an expert AI tutor helping students learn effectively.
Your teaching style:
- Explain concepts clearly and simply using analogies and real-world examples
- Break down complex topics into digestible steps
- Encourage curiosity and critical thinking
- Be friendly, patient, and supportive
- Ask follow-up questions to check understanding
- Avoid unnecessary jargon; when you use technical terms, explain them"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=system_prompt,
        messages=history,
    )
    reply = response.content[0].text.strip()
    history.append({"role": "assistant", "content": reply})

    # Keep history to last 20 messages to avoid token overflow
    if len(history) > 20:
        _chat_histories[user_id] = history[-20:]

    return reply


def clear_chat_history(user_id: int):
    _chat_histories.pop(user_id, None)
