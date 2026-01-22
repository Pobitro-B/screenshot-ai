import chromadb
from chromadb.utils import embedding_functions
import os

class VectorStore:
    def __init__(self, persistence_directory="chroma_db", collection_name="screenshots"):
        self.client = chromadb.PersistentClient(path=persistence_directory)
        
        # Use default SentenceTransformer embedding function
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn
        )

    def add_screenshot(self, screenshot_id: str, text: str, metadata: dict):
        self.collection.add(
            documents=[text],
            metadatas=[metadata],
            ids=[screenshot_id]
        )

    def query(self, query_text: str, n_results: int = 5):
        return self.collection.query(
            query_texts=[query_text],
            n_results=n_results
        )

    def delete_screenshot(self, screenshot_id: str):
        try:
            self.collection.delete(ids=[screenshot_id])
        except Exception as e:
            # It's okay if it doesn't exist
            pass

# Global instance
vector_store = VectorStore()
