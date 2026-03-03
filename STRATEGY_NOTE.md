# RAG Implementation Note (Updated)

### Chunking Strategy
The project uses **Fixed-Size Overlapping Chunking**.
- **Chunk Size**: 500 characters
- **Overlap**: 50 characters (10%)
- **Rationale**: 500 characters provides segments that are highly granular, and the 50-character overlap prevents information loss between boundary splits. This is ideal for scientific text where precise facts (like dosage amounts) shouldn't be fragmented.

### Retrieval & Vector Database
- **Vector DB**: I chose **ChromaDB** for its solid local persistence and simple API. It allows the chatbot to run quickly without needing an external cloud connection search. This ensures a **seamless and low-latency developer experience** compared to cloud-based options.
- **Embeddings**: Used the **`nomic-ai/nomic-embed-text-v1.5`** model via the `sentence-transformers` library. This is a powerful, lightweight model that generates high-quality 768-dimensional embeddings directly on the local instance.
- **Choice of Local over Cloud**: I opted for a local-first implementation as a primary architectural step. It provides a more transparent and iterative development process, allowing me to fine-tune retrieval filters and prompt structure with absolute speed. 
- **Top-K Selection**: The top **3** most relevant chunks are retrieved for each query.
- **Session Filtering**: Metadata filtering is used: every query specifies the `pdf_id` so that only the selected document is searched, preventing "knowledge leaking" from unrelated papers.

### Memory & Conversational Logic
- **Storage**: Implemented session-based history using a local **JSON-based flat file system**.
- **LLM Prompting**: I used **Groq's Llama-3.3-70B** as the generator. To prevent "hallucination," I structured the prompt to strictly require answers from the retrieved context. If the answer isn't in the chunks, the model is instructed to confess and avoid guessing.
- **Citation Logic**: The retrieval process captures page numbers as metadata, which the LLM is explicitly asked to cite in its final answer.
