import ollama

from app.memory.conversation import build_messages, remember
from app.services.rag import search_documents


MODEL = "qwen3:8b"

PLAIN_TEXT_RULES = """- Do not use Markdown formatting.
- Do not use #, *, **, _, or backticks.
- Use plain text only.
- Use simple numbered lists when needed.
"""


def build_rag_prompt(prompt: str, extra_rules: str = "") -> str:

    # Search uploaded documents
    context = "\n\n".join(
        match["text"]
        for match in search_documents(prompt)
    )

    return f"""
You are Bharath's Bot, an AI study assistant.

Use the uploaded document context as the primary source for the topic.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{prompt}

Instructions:
- Use the document context to understand the user's question and the relevant topic.
- If the document contains the answer, answer using that information.
- If the document contains only a question and not its answer, you may use your own knowledge to explain the answer clearly.
- Do not claim that information came from the uploaded document if it is not actually present there.
- Keep the answer clear and useful for studying.
{extra_rules}"""


def ask_ai(prompt: str, session_id: str):

    response = ollama.chat(
        model=MODEL,
        messages=build_messages(session_id, build_rag_prompt(prompt)),
        keep_alive="24h"
    )

    reply = response["message"]["content"]

    remember(session_id, prompt, reply)

    return reply


def stream_ai(prompt: str, session_id: str):

    stream = ollama.chat(
        model=MODEL,
        messages=build_messages(
            session_id,
            build_rag_prompt(prompt, PLAIN_TEXT_RULES)
        ),
        stream=True,
        keep_alive="24h"
    )

    full_response = ""

    for chunk in stream:

        text = chunk["message"]["content"]

        full_response += text

        yield text.encode("utf-8")

    remember(session_id, prompt, full_response)
