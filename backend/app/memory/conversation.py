from app.memory.system_prompt import SYSTEM_PROMPT

# In-memory history, one list per chat session. It is lost on restart.
MAX_MESSAGES = 20

_sessions: dict[str, list[dict]] = {}


def build_messages(session_id: str, prompt: str) -> list[dict]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        *_sessions.get(session_id, []),
        {"role": "user", "content": prompt},
    ]


def remember(session_id: str, question: str, answer: str) -> None:
    # Store the plain question, not the prompt with document context
    history = _sessions.get(session_id, []) + [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]
    _sessions[session_id] = history[-MAX_MESSAGES:]
