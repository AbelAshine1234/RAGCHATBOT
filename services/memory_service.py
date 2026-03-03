# services/memory_service.py
"""
Session-based conversation memory using JSON file storage.

Each session is stored as a separate JSON file in the ./sessions/ directory.
File format:
{
    "session_id": "abc123",
    "created_at": "2026-03-03T12:00:00",
    "updated_at": "2026-03-03T12:05:00",
    "messages": [
        {"role": "user",      "content": "What is RAG?"},
        {"role": "assistant", "content": "RAG stands for ..."}
    ]
}

Why JSON files?
- Zero infrastructure (no DB required)
- Human-readable / easy to debug
- Good enough for single-server demos and PoCs
"""

import os
import json
import uuid
from datetime import datetime, timezone

SESSIONS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "sessions")


def _ensure_dir():
    """Create the sessions directory if it doesn't exist."""
    os.makedirs(SESSIONS_DIR, exist_ok=True)


def _session_path(session_id: str) -> str:
    """Return the file path for a given session."""
    return os.path.join(SESSIONS_DIR, f"{session_id}.json")


# ─── CRUD ────────────────────────────────────────────────────────────────────

def create_session(session_id: str = None, pdf_id: str = None, name: str = None) -> dict:
    """
    Create a new conversation session.

    Parameters:
        session_id (str, optional): Custom session ID.  Auto-generated if omitted.
        pdf_id (str, optional): ID of the PDF this session belongs to.
        name (str, optional): Friendly name for the session.

    Returns:
        dict: The newly created session object.
    """
    _ensure_dir()
    if session_id is None:
        session_id = uuid.uuid4().hex[:12]

    now = datetime.now(timezone.utc).isoformat()
    session = {
        "session_id": session_id,
        "pdf_id": pdf_id,
        "name": name or f"Chat {session_id[:6]}",
        "created_at": now,
        "updated_at": now,
        "messages": [],
    }

    with open(_session_path(session_id), "w", encoding="utf-8") as f:
        json.dump(session, f, indent=2)

    return session


def get_session(session_id: str) -> dict | None:
    """
    Load session data from disk.

    Returns:
        dict or None: Session object, or None if the session does not exist.
    """
    path = _session_path(session_id)
    if not os.path.exists(path):
        return None

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def list_sessions(pdf_id: str = None) -> list[dict]:
    """
    List all sessions (id + timestamps, without full message history).

    Returns:
        list[dict]: Summary of each session.
    """
    _ensure_dir()
    sessions = []
    for filename in os.listdir(SESSIONS_DIR):
        if not filename.endswith(".json"):
            continue
        try:
            with open(os.path.join(SESSIONS_DIR, filename), "r", encoding="utf-8") as f:
                data = json.load(f)
            
            # Filter by pdf_id if provided
            if pdf_id and data.get("pdf_id") != pdf_id:
                continue
                
            sessions.append({
                "session_id": data["session_id"],
                "name": data.get("name", f"Chat {data['session_id'][:6]}"),
                "pdf_id": data.get("pdf_id"),
                "created_at": data["created_at"],
                "updated_at": data["updated_at"],
                "message_count": len(data["messages"]),
            })
        except:
            continue
            
    # Most recently updated first
    sessions.sort(key=lambda s: s["updated_at"], reverse=True)
    return sessions


def update_session_name(session_id: str, name: str) -> dict:
    """Update the friendly name of a session."""
    session = get_session(session_id)
    if session is None:
        raise ValueError(f"Session '{session_id}' not found")

    session["name"] = name
    session["updated_at"] = datetime.now(timezone.utc).isoformat()

    with open(_session_path(session_id), "w", encoding="utf-8") as f:
        json.dump(session, f, indent=2)

    return session


def delete_session(session_id: str) -> bool:
    """
    Delete a session file.

    Returns:
        bool: True if deleted, False if it didn't exist.
    """
    path = _session_path(session_id)
    if os.path.exists(path):
        os.remove(path)
        return True
    return False


# ─── Message helpers ─────────────────────────────────────────────────────────

def add_message(session_id: str, role: str, content: str) -> dict:
    """
    Append a message (user or assistant) to a session and persist to disk.

    Parameters:
        session_id (str): Target session.
        role       (str): "user" or "assistant".
        content    (str): Message text.

    Returns:
        dict: The updated session.

    Raises:
        ValueError: If the session does not exist.
    """
    session = get_session(session_id)
    if session is None:
        raise ValueError(f"Session '{session_id}' not found")

    session["messages"].append({"role": role, "content": content})
    session["updated_at"] = datetime.now(timezone.utc).isoformat()

    with open(_session_path(session_id), "w", encoding="utf-8") as f:
        json.dump(session, f, indent=2)

    return session


def get_messages(session_id: str) -> list[dict]:
    """
    Return the full message list for a session.

    Returns:
        list[dict]: List of {"role": ..., "content": ...} dicts.

    Raises:
        ValueError: If the session does not exist.
    """
    session = get_session(session_id)
    if session is None:
        raise ValueError(f"Session '{session_id}' not found")
    return session["messages"]
