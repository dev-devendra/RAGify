# backend/reranking/top_k_selector.py

from typing import List, Dict, Any

class TopKSelector:
    def __init__(self):
        print("[TopKSelector] Initialized.")

    async def select_top_k(self, reranked_chunks: List[Dict[str, Any]], k: int) -> List[Dict[str, Any]]:
        """Selects the top K chunks after reranking."""
        print(f"[TopKSelector] Selecting top {k} chunks.")
        if k <= 0:
            return []
        return reranked_chunks[:k]

# Example Usage
if __name__ == "__main__":
    import asyncio

    async def main():
        selector = TopKSelector()
        
        # Dummy reranked chunks
        reranked = [
            {"id": "rc_1", "rerank_score": 0.95, "metadata": {"doc_id": "doc_a", "page": 1, "content": "Chunk 1 content."}},
            {"id": "rc_2", "rerank_score": 0.88, "metadata": {"doc_id": "doc_b", "page": 2, "content": "Chunk 2 content."}},
            {"id": "rc_3", "rerank_score": 0.75, "metadata": {"doc_id": "doc_c", "page": 3, "content": "Chunk 3 content."}},
            {"id": "rc_4", "rerank_score": 0.60, "metadata": {"doc_id": "doc_d", "page": 4, "content": "Chunk 4 content."}},
        ]

        top_2_chunks = await selector.select_top_k(reranked, k=2)
        print("\n--- Top 2 Chunks ---")
        for chunk in top_2_chunks:
            print(f"ID: {chunk["id"]}, Score: {chunk["rerank_score"]:.4f}")

    asyncio.run(main())
