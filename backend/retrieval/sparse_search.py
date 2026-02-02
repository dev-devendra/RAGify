# backend/retrieval/sparse_search.py

import os
from typing import List, Dict, Any
from whoosh.index import create_in, open_dir
from whoosh.fields import Schema, TEXT, ID
from whoosh.qparser import QueryParser

class SparseSearch:
    def __init__(self, index_dir: str = "./whoosh_index"):
        self.index_dir = index_dir
        self.schema = Schema(doc_id=ID(stored=True, unique=True), content=TEXT(stored=True))
        self.index = self._get_or_create_index()
        print(f"[SparseSearch] Initialized with Whoosh index at: {index_dir}")

    def _get_or_create_index(self):
        if not os.path.exists(self.index_dir):
            os.makedirs(self.index_dir)
            return create_in(self.index_dir, self.schema)
        else:
            # Check if index is empty or corrupted, recreate if needed
            try:
                idx = open_dir(self.index_dir)
                # A simple check for index integrity or if it's empty
                if idx.is_empty():
                    print(f"[SparseSearch] Whoosh index at {self.index_dir} is empty, recreating.")
                    return create_in(self.index_dir, self.schema)
                return idx
            except Exception as e:
                print(f"[SparseSearch] Error opening Whoosh index at {self.index_dir}: {e}. Recreating index.")
                return create_in(self.index_dir, self.schema)

    async def add_document(self, doc_id: str, content: str):
        """Adds a document to the Whoosh index."""
        writer = self.index.writer()
        writer.add_document(doc_id=doc_id, content=content)
        writer.commit()
        print(f"[SparseSearch] Added document {doc_id} to Whoosh index.")

    async def search(self, query_text: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Performs a keyword-based sparse search using Whoosh."""
        print(f"[SparseSearch] Searching for keywords: '{query_text}'")
        
        results = []
        with self.index.searcher() as searcher:
            query_parser = QueryParser("content", self.index.schema)
            query = query_parser.parse(query_text)
            whoosh_results = searcher.search(query, limit=top_k)

            for hit in whoosh_results:
                results.append({
                    "id": hit["doc_id"],
                    "score": float(hit.score),
                    "metadata": {
                        "doc_id": hit["doc_id"],
                        "content": hit["content"]
                    }
                })
        print(f"[SparseSearch] Found {len(results)} results.")
        return results

    def reset_index(self):
        """Clears the Whoosh index."""
        if os.path.exists(self.index_dir):
            import shutil
            shutil.rmtree(self.index_dir)
        self.index = create_in(self.index_dir, self.schema)
        print("[SparseSearch] Whoosh index reset.")

# Example Usage
if __name__ == "__main__":
    import asyncio

    async def main():
        sparse_search = SparseSearch()
        sparse_search.reset_index()

        await sparse_search.add_document("doc_1", "This document talks about machine learning and artificial intelligence.")
        await sparse_search.add_document("doc_2", "Natural language processing is a subfield of AI.")
        await sparse_search.add_document("doc_3", "Whoosh is a pure Python search engine library.")

        query = "machine learning AI"
        results = await sparse_search.search(query, top_k=2)
        print("\n--- Sparse Search Results ---")
        for res in results:
            print(f"ID: {res["id"]}, Score: {res["score"]:.4f}, Content: {res["metadata"]["content"][:50]}...")

        query_whoosh = "Whoosh Python"
        results_whoosh = await sparse_search.search(query_whoosh, top_k=1)
        print("\n--- Sparse Search Results (Whoosh) ---")
        for res in results_whoosh:
            print(f"ID: {res["id"]}, Score: {res["score"]:.4f}, Content: {res["metadata"]["content"][:50]}...")

        sparse_search.reset_index()

    asyncio.run(main())
