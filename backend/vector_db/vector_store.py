# backend/vector_db/vector_store.py

import faiss # Requires faiss-cpu or faiss-gpu
import numpy as np
from typing import List, Dict, Any, Optional
import json
import os

class VectorStore:
    def __init__(self, dimension: int = 384, index_file: str = "faiss_index.bin", metadata_file: str = "faiss_metadata.json"):
        self.dimension = dimension
        self.index_file = index_file
        self.metadata_file = metadata_file
        self.index: Optional[faiss.IndexFlatL2] = None
        self.metadata: List[Dict[str, Any]] = [] # Stores metadata corresponding to each vector
        self.load_index()
        print(f"[VectorStore] Initialized with dimension: {dimension}")

    def load_index(self):
        """Loads the Faiss index and metadata from disk if they exist."""
        if os.path.exists(self.index_file):
            self.index = faiss.read_index(self.index_file)
            print(f"[VectorStore] Loaded Faiss index from {self.index_file}.")
        else:
            self.index = faiss.IndexFlatL2(self.dimension) # L2 distance for similarity
            print("[VectorStore] Created new Faiss IndexFlatL2.")
        
        if os.path.exists(self.metadata_file):
            with open(self.metadata_file, 'r') as f:
                self.metadata = json.load(f)
            print(f"[VectorStore] Loaded metadata from {self.metadata_file}.")
        else:
            self.metadata = []

    def save_index(self):
        """Saves the Faiss index and metadata to disk."""
        if self.index:
            faiss.write_index(self.index, self.index_file)
            print(f"[VectorStore] Saved Faiss index to {self.index_file}.")
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)
        print(f"[VectorStore] Saved metadata to {self.metadata_file}.")

    async def add_vector(self, vector: List[float], chunk_metadata: Dict[str, Any]):
        """Adds a single vector and its metadata to the index."""
        if self.index is None:
            raise ValueError("Faiss index not initialized.")

        np_vector = np.array([vector], dtype='float32')
        if np_vector.shape[1] != self.dimension:
            raise ValueError(f"Vector dimension mismatch: expected {self.dimension}, got {np_vector.shape[1]}")

        self.index.add(np_vector)
        self.metadata.append(chunk_metadata)
        self.save_index() # Save after each addition for simplicity; batch saving in production
        print("[VectorStore] Added vector to index.")

    async def search(self, query_vector: List[float], k: int = 5) -> List[Dict[str, Any]]:
        """Searches the Faiss index for the top k nearest neighbors."""
        if self.index is None:
            raise ValueError("Faiss index not initialized.")
        if self.index.ntotal == 0:
            print("[VectorStore] Index is empty, returning no results.")
            return []

        np_query_vector = np.array([query_vector], dtype='float32')
        if np_query_vector.shape[1] != self.dimension:
            raise ValueError(f"Query vector dimension mismatch: expected {self.dimension}, got {np_query_vector.shape[1]}")

        distances, indices = self.index.search(np_query_vector, k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx == -1: # Faiss returns -1 for non-found results if k is larger than ntotal
                continue
            results.append({
                "id": f"faiss_idx_{idx}",
                "score": float(1.0 / (1.0 + distances[0][i])), # Convert distance to a similarity score
                "metadata": self.metadata[idx]
            })
        print(f"[VectorStore] Found {len(results)} results.")
        return results

    def reset_index(self):
        """Clears the current index and metadata."""
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = []
        if os.path.exists(self.index_file):
            os.remove(self.index_file)
        if os.path.exists(self.metadata_file):
            os.remove(self.metadata_file)
        print("[VectorStore] Index and metadata reset.")

# Example Usage
if __name__ == "__main__":
    import asyncio

    async def main():
        DIMENSION = 384 # Matches all-MiniLM-L6-v2 output dimension
        vector_store = VectorStore(dimension=DIMENSION)

        # Reset for a clean start
        vector_store.reset_index()

        # Add some dummy vectors
        vec1 = np.random.rand(DIMENSION).tolist()
        meta1 = {"doc_id": "doc_a", "page": 1, "content": "The quick brown fox."}
        await vector_store.add_vector(vec1, meta1)

        vec2 = np.random.rand(DIMENSION).tolist()
        meta2 = {"doc_id": "doc_b", "page": 1, "content": "Jumps over the lazy dog."}
        await vector_store.add_vector(vec2, meta2)

        # Create a query vector similar to vec1
        query_vec = [x + 0.01 for x in vec1] # Slightly perturb vec1

        # Perform search
        results = await vector_store.search(query_vec, k=2)
        print("\n--- Faiss Search Results ---")
        for res in results:
            print(f"ID: {res["id"]}, Score: {res["score"]:.4f}, Content: {res["metadata"]["content"]}")

        # Clean up files created by the example
        if os.path.exists(vector_store.index_file):
            os.remove(vector_store.index_file)
        if os.path.exists(vector_store.metadata_file):
            os.remove(vector_store.metadata_file)

    asyncio.run(main())
