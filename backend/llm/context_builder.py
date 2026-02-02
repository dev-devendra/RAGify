# backend/llm/context_builder.py

from typing import List, Dict, Any

class ContextBuilder:
    def __init__(self):
        print("[ContextBuilder] Initialized.")

    async def build_context(self, chunks: List[Dict[str, Any]]) -> str:
        """Assembles the selected chunks into a coherent context string for the LLM."""
        print(f"[ContextBuilder] Building context from {len(chunks)} chunks.")
        
        # Simple concatenation for now. More advanced strategies could include:
        # - Summarization of individual chunks if they are too long.
        # - Adding metadata to each chunk's text (e.g., "Source: DocID, Page X: Content...").
        # - Using a specific separator that the LLM is trained on.
        
        context_parts = []
        for chunk in chunks:
            content = chunk["metadata"]["content"]
            doc_id = chunk["metadata"].get("doc_id", "N/A")
            page = chunk["metadata"].get("page", "N/A")
            context_parts.append(f"Document {doc_id}, Page {page}: {content}")

        return "\n\n".join(context_parts)

# Example Usage
if __name__ == "__main__":
    import asyncio

    async def main():
        builder = ContextBuilder()
        
        # Dummy chunks with metadata
        chunks = [
            {"id": "c1", "metadata": {"doc_id": "doc_1", "page": 1, "content": "The quick brown fox jumps over the lazy dog."}},
            {"id": "c2", "metadata": {"doc_id": "doc_1", "page": 2, "content": "The early bird catches the worm."}},
            {"id": "c3", "metadata": {"doc_id": "doc_2", "page": 1, "content": "Artificial intelligence is a rapidly growing field."}},
        ]

        context_string = await builder.build_context(chunks)
        print("\n--- Built Context ---")
        print(context_string)

    asyncio.run(main())
