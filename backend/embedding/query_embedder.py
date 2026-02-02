# backend/embedding/query_embedder.py

from typing import List
# from sentence_transformers import SentenceTransformer # Requires installation

class QueryEmbedder:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        # self.model = SentenceTransformer(model_name) # Initialize model in a real scenario
        print(f"[QueryEmbedder] Initialized with model: {model_name}")

    async def embed_query(self, query_text: str) -> List[float]:
        """Generates a vector embedding for the given query text."""
        print(f"[QueryEmbedder] Embedding query: '{query_text}'")
        # In a real implementation, you'd use self.model.encode(query_text)
        # For now, return a dummy embedding
        dummy_embedding = [i * 0.01 for i in range(768)] # e.g., for all-MiniLM-L6-v2
        return dummy_embedding[:1536] if len(dummy_embedding) > 1536 else dummy_embedding # Ensure size doesn't exceed 1536 for dummy

# Example Usage
if __name__ == "__main__":
    import asyncio

    async def main():
        embedder = QueryEmbedder()
        query = "What are the benefits of RAG?"
        embedding = await embedder.embed_query(query)
        print(f"Embedding for '{query}': {embedding[:5]}...") # Print first 5 elements

    asyncio.run(main())
