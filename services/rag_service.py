# services/rag_service.py
"""
RAG Orchestrator — ties together embedding, retrieval, memory, and generation.

Flow for a single user question:
  1. Load conversation history from the session.
  2. Embed the user question.
  3. Query the vector DB for top-K relevant chunks.
  4. Build a context string from the retrieved chunks.
  5. Call the LLM with (context + history + question).
  6. Persist the new user + assistant messages in the session.
  7. Return everything the route needs.
"""

from services.embed_service import embed_text
from services.vector_service import query_collection
from services.llm_service import generate_answer
from services.memory_service import add_message, get_messages


def ask(session_id: str, question: str, collection_name: str = "pdf_collection", top_k: int = 3) -> dict:
    """
    End-to-end RAG query within a conversation session.

    Parameters:
        session_id      (str): Active session ID.
        question        (str): User's question.
        collection_name (str): ChromaDB collection to search.
        top_k           (int): Number of chunks to retrieve.

    Returns:
        dict: {
            "session_id": str,
            "question":   str,
            "answer":     str,
            "sources":    list[dict]   — retrieved chunks with page numbers
        }
    """
    # 1. Load session to get metadata (pdf_id)
    from services.memory_service import get_session as _gs, update_session_name
    session = _gs(session_id)
    if not session:
        raise ValueError(f"Session '{session_id}' not found")
    
    pdf_id = session.get("pdf_id")
    history = session.get("messages", [])

    # 2. Embed the question
    question_embedding = embed_text([question])[0]

    # 3. Retrieve relevant chunks (with pdf_id filter)
    retrieved_chunks = query_collection(collection_name, question_embedding, top_k=top_k, pdf_id=pdf_id)

    if not retrieved_chunks:
        answer = "I couldn't find any information for this document in the database. Please re-upload the PDF to make sure it's correctly indexed with the new session management system."
        add_message(session_id, "user", question)
        add_message(session_id, "assistant", answer)
        return {
            "session_id": session_id,
            "question": question,
            "answer": answer,
            "sources": [],
        }

    # 4. Build context
    context_parts = []
    sources = []
    for chunk in retrieved_chunks:
        page = chunk.get("page", "unknown")
        text = chunk.get("text", "")
        context_parts.append(f"[Page {page}]\n{text}")
        sources.append({"page": page, "text": text})

    context = "\n\n".join(context_parts)

    # 5. Generate answer (history gives the LLM follow-up awareness)
    answer = generate_answer(context, question, history=history)

    # 6. Persist both turns in the session
    add_message(session_id, "user", question)
    add_message(session_id, "assistant", answer)

    # 7. Name the session if it's the first message
    if not history:
        # Simple name: first 5 words of question
        short_name = " ".join(question.split()[:5])
        if len(question.split()) > 5:
            short_name += "..."
        update_session_name(session_id, short_name)

    # 7. Return
    return {
        "session_id": session_id,
        "question": question,
        "answer": answer,
        "sources": sources,
    }
