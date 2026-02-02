# backend/embedding/embedding_service.py

from typing import List
from sentence_transformers import SentenceTransformer # Requires sentence-transformers

class EmbeddingService:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        try:
            self.model = SentenceTransformer(model_name)
            print(f"[EmbeddingService] Initialized with model: {model_name}")
        except Exception as e:
            print(f"[EmbeddingService] Error loading SentenceTransformer model {model_name}: {e}")
            print("Please ensure you have an active internet connection or the model is cached locally.")
            self.model = None

    async def embed_text(self, text_content: str) -> List[float]:
        """Generates a vector embedding for the given text content."""
        if not self.model:
            print("[EmbeddingService] Model not loaded, returning dummy embedding.")
            return [0.0] * 384 # Default dimension for all-MiniLM-L6-v2

        print(f"[EmbeddingService] Embedding text (first 50 chars): '{text_content[:50]}...'")
        # SentenceTransformer.encode returns a numpy array, convert to list
        embedding = self.model.encode(text_content).tolist()
        return embedding

    # If multi-modal embeddings are required, add a separate method here
    # async def embed_multi_modal(self, text_content: str, image_path: str) -> List[float]:
    #     pass # Requires a multi-modal model like CLIP or custom fusion

# Example Usage
if __name__ == "__main__":
    import asyncio
    import numpy as np # For comparing embedding types

    async def main():
        embedder = EmbeddingService()
        text = "This is a sample text for embedding."
        embedding = await embedder.embed_text(text)
        
        if embedding:
            print(f"\n--- Generated Embedding (first 5 elements) ---")
            print(embedding[:5])
            print(f"Embedding length: {len(embedding)}")
            # Verify type
            print(f"Embedding type: {type(embedding)}")
            if isinstance(embedding, list):
                print("Embedding is a list (correct).")
            else:
                print("Embedding is NOT a list (incorrect for this example). Please check conversion.")
        else:
            print("Failed to generate embedding.")

    asyncio.run(main())
