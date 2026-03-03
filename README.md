# RAG Chatbot | Creatine Research Assistant

An end-to-end Retrieval-Augmented Generation (RAG) system designed to answer questions specifically about scientific research.

## 🧠 Development Philosophy: The Local-First Approach
For this initial implementation, I deliberately chose a **Local-First setup** (ChromaDB + SentenceTransformers) rather than cloud-based services.
- **Better Developer Experience**: Working locally allowed for instant iteration, zero latency on embedding generation, and full control over the database environment.
- **First Step Optimization**: As a primary step in building this RAG system, using local models ensured that the core logic—chunking, retrieval-filtering, and grounded generation—is robust without the costs or potential connectivity issues of external cloud providers.
- **Privacy & Speed**: This architecture keeps all document data on my own machine, making it privacy-preserving and highly responsive.

## 🚀 Key Features

### 📂 Document Management
- **Permanent PDF Storage**: Uploaded files are safely stored in a local `uploads/` directory for persistent access.
- **Automated Ingestion**: Page-by-page text extraction, intelligent chunking, and local vector indexing.
- **Document-Specific Isolation**: The chatbot knows which document you're currently viewing and *only* searches that file.
- **PDF Library**: A sidebar that lets you browse and switch between all uploaded documents instantly.

### 💬 Advanced Chat Capabilities
- **Session-Based Memory**: Full conversation history persistence using local JSON storage.
- **Follow-up Awareness**: The AI understands context and can handle sequential questions like "What about dosage?" or "Tell me more about the first point."
- **Smart Session Naming**: Automatically renames generic chat IDs to descriptive names based on your first question (e.g., "What is Creatine...").
- **Grounded Responses with Citations**: The system is hard-coded to avoid hallucinations, citing specific **page numbers** from the PDF for ogni piece of info.

### 🎨 Premium User Experience
- **Fluid Sidebar System**: Organize your research by grouping chat sessions under their respective PDFs.
- **Deep Selection Hub**: A dedicated landing screen to guide you through starting a new document or resuming an old one.
- **Ingestion Progress Tracking**: Real-time visual progress bars during the parsing and embedding phase.
- **Responsive Dark-Mode UI**: A modern, glassmorphic design that feels premium and responsive across devices.

## 🛠️ Technology Stack
- **Backend**: Flask (Python)
- **Frontend**: React (Redux Toolkit, Vite)
- **LLM**: Groq (Llama-3.3-70B-Versatile) — Ultra-fast inference.
- **Embeddings**: Nomic Local (running on CPU/GPU via `sentence-transformers`).
- **Vector Database**: ChromaDB (Local Persistent Storage).
- **Session Memory**: Local JSON-based logic.

## ⚙️ Setup & Installation

### 1. Prerequisites
- Python 3.10+
- Node.js & npm

### 2. Environment Variables
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=your_groq_api_key_here
```

### 3. Run Backend
```bash
# In the root 'rag/' directory
python -m venv env
source env/bin/activate # Or env\Scripts\activate on Windows
pip install -r requirements.txt
python app.py
```

### 4. Run Frontend
```bash
# In the 'rag/frontend/' directory
npm install
npm run dev
```

## 📚 Usage
1. Upload a research document (e.g., Creatine paper).
2. Select the document from the sidebar list.
3. Start a new session and begin chatting about the content!
