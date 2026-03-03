# routes.py
"""
Flask Blueprint — all REST API endpoints.

Endpoints:
  POST   /upload              Upload & ingest a PDF
  POST   /sessions            Create a new conversation session
  GET    /sessions            List all sessions
  GET    /sessions/<id>       Get a single session (with full history)
  DELETE /sessions/<id>       Delete a session
  POST   /chat                Ask a question within a session
"""

import os
from flask import Blueprint, request, jsonify
from flasgger import swag_from

from services.pdf_service import parse_pdf
from services.chunk_service import chunk_text
from services.embed_service import embed_text
from services.vector_service import add_documents
from services.memory_service import (
    create_session,
    get_session,
    list_sessions,
    delete_session,
)
from services.rag_service import ask
from utils.file_utils import save_pdf

routes_bp = Blueprint("routes", __name__)


# ──────────────────────────────────────────────────────────────────────────────
# 1. UPLOAD / INGEST
# ──────────────────────────────────────────────────────────────────────────────
@routes_bp.route("/pdfs", methods=["GET"])
@swag_from({
    "tags": ["Document Ingestion"],
    "summary": "List all uploaded PDFs",
    "responses": {
        200: {
            "description": "List of PDF filenames",
            "schema": {
                "type": "array",
                "items": {"type": "string"},
                "example": ["doc1.pdf", "doc2.pdf"]
            },
        },
    },
})
def list_pdfs():
    """List filenames in the uploads directory."""
    from utils.file_utils import UPLOAD_FOLDER
    if not os.path.exists(UPLOAD_FOLDER):
        return jsonify([])
    files = [f for f in os.listdir(UPLOAD_FOLDER) if f.lower().endswith(".pdf")]
    return jsonify(files)


@routes_bp.route("/upload", methods=["POST"])
@swag_from({
    "tags": ["Document Ingestion"],
    "summary": "Upload and ingest a PDF document",
    "description": (
        "Accepts a PDF file, extracts text page-by-page, splits it into "
        "overlapping 500-char chunks, generates embeddings with "
        "nomic-embed-text-v1.5, and upserts the vectors into ChromaDB."
    ),
    "consumes": ["multipart/form-data"],
    "parameters": [
        {
            "name": "file",
            "in": "formData",
            "type": "file",
            "required": True,
            "description": "PDF file to upload",
        }
    ],
    "responses": {
        200: {
            "description": "PDF ingested successfully",
            "schema": {
                "type": "object",
                "properties": {
                    "message": {"type": "string", "example": "PDF parsed, embedded and stored"},
                    "pages_parsed": {"type": "integer", "example": 12},
                    "chunks_created": {"type": "integer", "example": 47},
                    "pdf_id": {"type": "string", "example": "contract.pdf"},
                },
            },
        },
        400: {
            "description": "No file provided",
            "schema": {
                "type": "object",
                "properties": {
                    "error": {"type": "string", "example": "No file uploaded"},
                },
            },
        },
    },
})
def upload_pdf():
    """Upload and ingest a PDF."""
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "No file uploaded"}), 400

    filepath = save_pdf(file)

    # 1. Parse PDF
    pages = parse_pdf(filepath)

    if not pages:
        return jsonify({"error": "No text could be extracted from this PDF. It might be a scanned image or empty."}), 400

    all_chunks = []
    metadatas = []
    ids = []

    pdf_id = file.filename
    # 2. Chunk each page
    for page in pages:
        chunks = chunk_text(page["text"])
        for i, chunk in enumerate(chunks):
            # If chunk is just whitespace, skip
            if not chunk.strip():
                continue
            all_chunks.append(chunk)
            metadatas.append({
                "page": page["page_number"],
                "text": chunk,
                "pdf_id": pdf_id,
            })
            ids.append(f"{pdf_id}_{page['page_number']}_{i}")

    if not all_chunks:
        return jsonify({"error": "No useful text chunks found in the PDF."}), 400

    # 3. Embed
    embeddings = embed_text(all_chunks)

    # 4. Store in ChromaDB
    add_documents("pdf_collection", embeddings, metadatas, ids)

    return jsonify({
        "message": "PDF parsed, embedded and stored",
        "pages_parsed": len(pages),
        "chunks_created": len(all_chunks),
        "pdf_id": pdf_id,
    })


# ──────────────────────────────────────────────────────────────────────────────
# 2. SESSION MANAGEMENT
# ──────────────────────────────────────────────────────────────────────────────
@routes_bp.route("/sessions", methods=["POST"])
@swag_from({
    "tags": ["Sessions"],
    "summary": "Create a new conversation session",
    "description": (
        "Creates a new session. Optionally supply your own session_id; "
        "otherwise one is auto-generated."
    ),
    "parameters": [
        {
            "name": "body",
            "in": "body",
            "required": False,
            "schema": {
                "type": "object",
                "properties": {
                    "session_id": {
                        "type": "string",
                        "description": "Custom session ID (optional)",
                        "example": "my-session-01",
                    },
                },
            },
        }
    ],
    "responses": {
        201: {
            "description": "Session created",
            "schema": {
                "type": "object",
                "properties": {
                    "session_id":  {"type": "string", "example": "a1b2c3d4e5f6"},
                    "created_at":  {"type": "string", "example": "2026-03-03T12:00:00+00:00"},
                    "updated_at":  {"type": "string", "example": "2026-03-03T12:00:00+00:00"},
                    "messages":    {"type": "array", "items": {"type": "object"}, "example": []},
                },
            },
        },
    },
})
def create_session_route():
    """Create a new conversation session."""
    data = request.get_json(silent=True) or {}
    session_id = data.get("session_id")
    pdf_id = data.get("pdf_id")
    name = data.get("name")
    session = create_session(session_id, pdf_id=pdf_id, name=name)
    return jsonify(session), 201


@routes_bp.route("/sessions", methods=["GET"])
@swag_from({
    "tags": ["Sessions"],
    "summary": "List all conversation sessions",
    "description": "Returns a summary of every session (without full message history).",
    "responses": {
        200: {
            "description": "List of sessions",
            "schema": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "session_id":    {"type": "string"},
                        "created_at":    {"type": "string"},
                        "updated_at":    {"type": "string"},
                        "message_count": {"type": "integer"},
                    },
                },
            },
        },
    },
})
def list_sessions_route():
    """List all conversation sessions."""
    pdf_id = request.args.get("pdf_id")
    return jsonify(list_sessions(pdf_id=pdf_id))


@routes_bp.route("/sessions/<session_id>", methods=["GET"])
@swag_from({
    "tags": ["Sessions"],
    "summary": "Get a single session with full conversation history",
    "parameters": [
        {
            "name": "session_id",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Session ID",
        }
    ],
    "responses": {
        200: {
            "description": "Full session object",
            "schema": {
                "type": "object",
                "properties": {
                    "session_id":  {"type": "string"},
                    "created_at":  {"type": "string"},
                    "updated_at":  {"type": "string"},
                    "messages": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "role":    {"type": "string", "example": "user"},
                                "content": {"type": "string", "example": "What is RAG?"},
                            },
                        },
                    },
                },
            },
        },
        404: {
            "description": "Session not found",
            "schema": {
                "type": "object",
                "properties": {
                    "error": {"type": "string", "example": "Session not found"},
                },
            },
        },
    },
})
def get_session_route(session_id):
    """Retrieve a session by ID."""
    session = get_session(session_id)
    if session is None:
        return jsonify({"error": "Session not found"}), 404
    return jsonify(session)


@routes_bp.route("/sessions/<session_id>", methods=["DELETE"])
@swag_from({
    "tags": ["Sessions"],
    "summary": "Delete a conversation session",
    "parameters": [
        {
            "name": "session_id",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Session ID to delete",
        }
    ],
    "responses": {
        200: {
            "description": "Session deleted",
            "schema": {
                "type": "object",
                "properties": {
                    "message": {"type": "string", "example": "Session deleted"},
                },
            },
        },
        404: {
            "description": "Session not found",
            "schema": {
                "type": "object",
                "properties": {
                    "error": {"type": "string", "example": "Session not found"},
                },
            },
        },
    },
})
def delete_session_route(session_id):
    """Delete a session."""
    if delete_session(session_id):
        return jsonify({"message": "Session deleted"})
    return jsonify({"error": "Session not found"}), 404


# ──────────────────────────────────────────────────────────────────────────────
# 3. CHAT (RAG + Memory)
# ──────────────────────────────────────────────────────────────────────────────
@routes_bp.route("/chat", methods=["POST"])
@swag_from({
    "tags": ["Chat"],
    "summary": "Ask a question within a session (RAG + memory)",
    "description": (
        "Embeds the question, retrieves the top-K most relevant document "
        "chunks from ChromaDB, injects prior conversation history, and "
        "calls the LLM (Groq / LLaMA 3 70B) to produce a grounded answer. "
        "Both the question and the answer are persisted in the session for "
        "follow-up awareness."
    ),
    "parameters": [
        {
            "name": "body",
            "in": "body",
            "required": True,
            "schema": {
                "type": "object",
                "required": ["session_id", "question"],
                "properties": {
                    "session_id": {
                        "type": "string",
                        "description": "Session to use for conversation memory",
                        "example": "a1b2c3d4e5f6",
                    },
                    "question": {
                        "type": "string",
                        "description": "User question about the uploaded documents",
                        "example": "What are the side effects of ibuprofen?",
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "Number of chunks to retrieve (default 3)",
                        "example": 3,
                    },
                },
            },
        }
    ],
    "responses": {
        200: {
            "description": "Answer generated successfully",
            "schema": {
                "type": "object",
                "properties": {
                    "session_id": {"type": "string"},
                    "question":   {"type": "string"},
                    "answer":     {"type": "string"},
                    "sources": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "page": {"type": "integer"},
                                "text": {"type": "string"},
                            },
                        },
                    },
                },
            },
        },
        400: {
            "description": "Missing required fields",
            "schema": {
                "type": "object",
                "properties": {
                    "error": {"type": "string"},
                },
            },
        },
        404: {
            "description": "Session not found",
            "schema": {
                "type": "object",
                "properties": {
                    "error": {"type": "string", "example": "Session 'xyz' not found"},
                },
            },
        },
    },
})
def chat():
    """Ask a question (RAG + conversation memory)."""
    data = request.get_json()
    session_id = data.get("session_id")
    question = data.get("question")
    top_k = data.get("top_k", 3)

    if not session_id:
        return jsonify({"error": "session_id is required"}), 400
    if not question:
        return jsonify({"error": "question is required"}), 400

    # Verify session exists
    from services.memory_service import get_session as _gs
    if _gs(session_id) is None:
        return jsonify({"error": f"Session '{session_id}' not found"}), 404

    result = ask(session_id, question, top_k=top_k)
    return jsonify(result)