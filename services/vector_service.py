# services/vector_service.py
import chromadb
import os

_client = None

def get_client():
    global _client
    if _client is None:
        # chroma_db path is consistent with your existing setup
        _client = chromadb.PersistentClient(path="./chroma_db")
    return _client

def get_collection(collection_name="pdf_collection"):
    client = get_client()
    return client.get_or_create_collection(name=collection_name)

def add_documents(collection_name, embeddings, metadatas, ids):
    """
    Store vectors and metadata in local ChromaDB.
    """
    collection = get_collection(collection_name)
    # ChromaDB accepts list of embeddings, list of metadatas, list of ids
    collection.add(
        embeddings=embeddings,
        metadatas=metadatas,
        ids=ids
    )

def query_collection(collection_name, query_embedding, top_k=3, pdf_id=None):
    """
    Query local ChromaDB with optional pdf_id metadata filtering.
    """
    collection = get_collection(collection_name)

    where_filter = None
    if pdf_id:
        where_filter = {"pdf_id": pdf_id}

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where=where_filter
    )

    # Returns the list of metadata dictionaries for the first (and only) query vector
    if results and results["metadatas"]:
        return results["metadatas"][0]
    return []