# backend/retrieval/result_merger.py

from typing import List, Dict, Any

class ResultMerger:
    def __init__(self):
        print("[ResultMerger] Initialized.")

    async def merge_and_score(self, vector_results: List[Dict[str, Any]], sparse_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Merges and re-ranks results from vector and sparse searches."""
        print("[ResultMerger] Merging and scoring results.")

        # Simple Reciprocal Rank Fusion (RRF) for demonstration
        # In a real scenario, you might have more sophisticated merging strategies
        merged_scores = {}

        def rrf_score(rank, k=60): # k is a tuning parameter
            return 1.0 / (k + rank)

        # Process vector search results
        for i, res in enumerate(vector_results):
            doc_id = res["metadata"]["doc_id"]
            if doc_id not in merged_scores:
                merged_scores[doc_id] = {"score": 0.0, "chunks": []}
            merged_scores[doc_id]["score"] += rrf_score(i + 1) # Ranks are 1-based
            merged_scores[doc_id]["chunks"].append(res)
        
        # Process sparse search results
        for i, res in enumerate(sparse_results):
            doc_id = res["metadata"]["doc_id"]
            if doc_id not in merged_scores:
                merged_scores[doc_id] = {"score": 0.0, "chunks": []}
            merged_scores[doc_id]["score"] += rrf_score(i + 1)
            merged_scores[doc_id]["chunks"].append(res)

        # Convert merged scores back to a list of results, prioritizing higher scores
        final_results = []
        for doc_id, data in sorted(merged_scores.items(), key=lambda item: item[1]["score"], reverse=True):
            # For simplicity, just taking the first chunk from each document for the final list
            # In a real system, you might combine chunks or select the best one
            if data["chunks"]:
                best_chunk = sorted(data["chunks"], key=lambda x: x.get("score", 0.0), reverse=True)[0]
                final_results.append({
                    "id": best_chunk["id"],
                    "score": data["score"], # Use the RRF merged score
                    "metadata": best_chunk["metadata"]
                })

        return final_results

# Example Usage
if __name__ == "__main__":
    import asyncio

    async def main():
        merger = ResultMerger()

        # Dummy vector search results
        vector_res = [
            {"id": "v_doc_1", "score": 0.9, "metadata": {"doc_id": "doc_1", "page": 1, "content": "Vector content 1"}},
            {"id": "v_doc_2", "score": 0.8, "metadata": {"doc_id": "doc_2", "page": 1, "content": "Vector content 2"}},
        ]

        # Dummy sparse search results
        sparse_res = [
            {"id": "s_doc_2", "score": 0.95, "metadata": {"doc_id": "doc_2", "page": 1, "content": "Sparse content 2"}},
            {"id": "s_doc_3", "score": 0.7, "metadata": {"doc_id": "doc_3", "page": 1, "content": "Sparse content 3"}},
        ]

        merged = await merger.merge_and_score(vector_res, sparse_res)
        print("\n--- Merged Results ---")
        for res in merged:
            print(f"Doc ID: {res["metadata"]["doc_id"]}, Merged Score: {res["score"]:.4f}, Content: {res["metadata"]["content"][:50]}...")

    asyncio.run(main())
