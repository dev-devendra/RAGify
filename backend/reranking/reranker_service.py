# backend/reranking/reranker_service.py

from typing import List, Dict, Any
from sentence_transformers import CrossEncoder # Requires sentence_transformers

class RerankerService:
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model_name = model_name
        try:
            self.cross_encoder = CrossEncoder(model_name)
            print(f"[RerankerService] Initialized with cross-encoder model: {model_name}")
        except Exception as e:
            print(f"[RerankerService] Error loading CrossEncoder model {model_name}: {e}")
            print("Please ensure you have an active internet connection or the model is cached locally.")
            self.cross_encoder = None

    async def rerank(self, query: str, retrieved_chunks: List[Dict[str, Any]], top_n: int = 5) -> List[Dict[str, Any]]:
        """Reranks retrieved chunks based on their relevance to the query using a cross-encoder.
        Also applies metadata filters.
        """
        print(f"[RerankerService] Reranking {len(retrieved_chunks)} chunks for query: '{query}'")

        # 1. Apply Metadata Filters (Mocked for now)
        filtered_chunks = self._apply_metadata_filters(retrieved_chunks, query) # Example: filter by doc type, date, etc.
        print(f"[RerankerService] {len(filtered_chunks)} chunks after metadata filtering.")

        if not filtered_chunks:
            return []

        # 2. Cross-Encoder Reranking
        if not self.cross_encoder:
            print("[RerankerService] Cross-encoder model not loaded, skipping reranking.")
            # Fallback to original scores if reranker is not available
            for chunk in filtered_chunks:
                chunk["rerank_score"] = chunk.get("score", 0.0)
            return sorted(filtered_chunks, key=lambda x: x.get("rerank_score", 0.0), reverse=True)[:top_n]


        # Prepare (query, chunk_content) pairs for the cross-encoder
        sentence_pairs = [(query, chunk["metadata"]["content"]) for chunk in filtered_chunks]
        
        # Predict scores using the cross-encoder
        scores = self.cross_encoder.predict(sentence_pairs).tolist() # Convert numpy array to list
        
        # Attach rerank scores to chunks
        for i, chunk in enumerate(filtered_chunks):
            chunk["rerank_score"] = scores[i]
            
        # Sort by rerank_score
        reranked_chunks = sorted(filtered_chunks, key=lambda x: x["rerank_score"], reverse=True)
        
        return reranked_chunks[:top_n]

    def _apply_metadata_filters(self, chunks: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        """Applies metadata filters to the chunks. This is a placeholder.
        For example, you might filter chunks based on 'doc_type' metadata from the query.
        """
        print("[RerankerService] Applying metadata filters (mocked).")
        # Example: If query contains "financial report", filter chunks with metadata {"doc_type": "report"}
        # For now, no actual filtering is done unless specific logic is added.
        return chunks

# Example Usage
if __name__ == "__main__":
    import asyncio

    async def main():
        reranker = RerankerService()
        query = "What is the capital of France?"
        
        # Dummy retrieved chunks (e.g., from hybrid retrieval)
        retrieved_chunks = [
            {"id": "rc_1", "score": 0.7, "metadata": {"doc_id": "doc_a", "page": 1, "content": "Paris is the capital and most populous city of France."}},
            {"id": "rc_2", "score": 0.6, "metadata": {"doc_id": "doc_b", "page": 2, "content": "The Eiffel Tower is in Paris."}},
            {"id": "rc_3", "score": 0.8, "metadata": {"doc_id": "doc_c", "page": 3, "content": "Berlin is the capital of Germany."}},
            {"id": "rc_4", "score": 0.5, "metadata": {"doc_id": "doc_d", "page": 4, "content": "France is a country in Western Europe."}},
        ]

        reranked_results = await reranker.rerank(query, retrieved_chunks, top_n=2)
        print("\n--- Reranked Results ---")
        for res in reranked_results:
            print(f"ID: {res["id"]}, Rerank Score: {res["rerank_score"]:.4f}, Content: {res["metadata"]["content"][:50]}...")

    asyncio.run(main())
