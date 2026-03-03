# services/llm_service.py
"""
LLM Service — Groq (free tier, LLaMA 3 70B).

Responsibilities:
  1. Maintain a single reusable Groq client.
  2. Build a system + chat message sequence that includes:
       - A system prompt restricting the model to the retrieved context.
       - Prior conversation history (for follow-up questions).
       - The new user question with the retrieved context injected.
  3. Call the Groq Chat Completions API and return the answer text.

Why Groq?
  - Free tier with generous rate limits.
  - Extremely fast inference (LPU hardware).
  - Compatible OpenAI-like API surface.
"""

import os
from groq import Groq

_client = None


def get_client() -> Groq:
    """
    Lazy-initialise and return a singleton Groq client.

    Raises:
        ValueError: If GROQ_API_KEY is not set.
    """
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not set in environment")
        _client = Groq(api_key=api_key)
    return _client


SYSTEM_PROMPT = (
    "You are a helpful document assistant. "
    "Answer the user's question using ONLY the context provided in the latest user message. "
    "If the answer cannot be found in the context, say: "
    '"I cannot find this information in the provided document." '
    "Always cite the page number when available."
)


def generate_answer(context: str, question: str, history: list[dict] = None) -> str:
    """
    Generate an answer grounded in retrieved context, optionally using
    prior conversation history for follow-up awareness.

    Parameters:
        context  (str):        Concatenated top-K chunk texts.
        question (str):        The current user question.
        history  (list[dict]): Prior messages [{"role": "user"|"assistant", "content": "..."}].
                               Pass an empty list or None for a fresh conversation.

    Returns:
        str: The assistant's answer text.
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Inject conversation history so the model can handle follow-ups
    if history:
        messages.extend(history)

    # Build the final user message with the retrieved context prepended
    user_content = (
        f"Context (retrieved from the uploaded documents):\n"
        f"---\n{context}\n---\n\n"
        f"Question: {question}"
    )
    messages.append({"role": "user", "content": user_content})

    client = get_client()
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=0,
    )

    return response.choices[0].message.content.strip()