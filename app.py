# app.py
"""
Application entry-point.

- Creates the Flask app
- Loads environment variables from .env
- Registers the API blueprint
- Configures Swagger UI (Flasgger) at /apidocs
"""

from flask import Flask
from flask_cors import CORS
from flasgger import Swagger
from dotenv import load_dotenv
from routes import routes_bp

load_dotenv()  # load GROQ_API_KEY (and any future keys) from .env


def create_app():
    app = Flask(__name__)
    CORS(app, resources={r"/*": {"origins": "*"}})  # allow React dev server to call the API

    # ── Swagger / OpenAPI config ──────────────────────────────────────────
    app.config["SWAGGER"] = {
        "title": "RAG Chatbot API",
        "description": (
            "A Retrieval-Augmented Generation chatbot.\n\n"
            "**Stack:** Flask · ChromaDB · Nomic Embeddings · Groq (LLaMA 3 70B)\n\n"
            "### Workflow\n"
            "1. **Upload** a PDF via `POST /upload`.\n"
            "2. **Create a session** via `POST /sessions`.\n"
            "3. **Chat** via `POST /chat` (provide `session_id` + `question`).\n"
            "4. Follow-up questions within the same session are context-aware.\n"
        ),
        "version": "1.0.0",
        "termsOfService": "",
        "specs_route": "/apidocs/",
    }
    Swagger(app)

    # ── Register routes ───────────────────────────────────────────────────
    app.register_blueprint(routes_bp)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)