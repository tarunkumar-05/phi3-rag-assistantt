import chromadb
from typing import List, Optional
import os
import io
from pypdf import PdfReader
from app.core.config import get_settings

settings = get_settings()

class RAGEngine:
    def __init__(self):
        # We will use the local filesystem for ChromaDB persistence
        db_path = os.path.join(os.getcwd(), "chroma_db")
        self.client = chromadb.PersistentClient(path=db_path)
        
        # In this simple implementation, we don't strictly define an embedding function here
        # because Ollama provides embeddings via its own API, or Chroma can use its default 
        # all-MiniLM-L6-v2. To keep it fully offline without downloading extra heavy models 
        # via Python, we'll use Chroma's default which downloads a small model on first run,
        # OR we can manually embed using Ollama. For simplicity in this local MVP, we let
        # Chroma handle the embeddings automatically (it's a small local model).
        self.collection = self.client.get_or_create_collection(name="offline_documents")

    def process_pdf(self, file_content: bytes, filename: str) -> str:
        """Parses a PDF and stores its chunks in ChromaDB."""
        reader = PdfReader(io.BytesIO(file_content))
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        
        # Extremely simple chunking strategy
        chunk_size = 1000
        chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
        
        ids = [f"{filename}_{i}" for i in range(len(chunks))]
        metadatas = [{"source": filename} for _ in chunks]
        
        # Add to ChromaDB (it will generate embeddings automatically using its default local model)
        self.collection.add(
            documents=chunks,
            metadatas=metadatas,
            ids=ids
        )
        return filename

    def query_context(self, query: str, n_results: int = 2) -> Optional[str]:
        """Queries the vector DB for context relevant to the user query."""
        if self.collection.count() == 0:
            return None
            
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        if results['documents'] and results['documents'][0]:
            # Combine the top chunks into a single context string
            return "\n".join(results['documents'][0])
        return None

rag_engine = RAGEngine()
