# backend/response/response_formatter.py

import json
from datetime import datetime
from typing import Dict, Any, List

class ResponseFormatter:
    def __init__(self):
        print("[ResponseFormatter] Initialized.")

    async def format_response(
        self, 
        llm_output: Dict[str, Any], 
        retrieved_chunks: List[Dict[str, Any]], 
        query: str, 
        trace_id: str
    ) -> Dict[str, Any]:
        """Formats the final response including answer, sources, scores, and trace ID."""
        print("[ResponseFormatter] Formatting final response.")

        generated_answer = llm_output.get("generated_text", "No answer generated.")
        model_used = llm_output.get("model_used", "unknown")

        # Extract and format sources for traceability
        sources = []
        for chunk in retrieved_chunks:
            metadata = chunk.get("metadata", {})
            sources.append({
                "document_id": metadata.get("doc_id", "N/A"),
                "page": metadata.get("page", "N/A"),
                "text_snippet": metadata.get("content", ""),
                "relevance_score": chunk.get("rerank_score", chunk.get("score", 0.0)) # Use rerank_score if available
            })

        # Calculate an overall confidence score (simple average for now)
        overall_score = sum(s["relevance_score"] for s in sources) / len(sources) if sources else 0.0

        return {
            "query": query,
            "answer": generated_answer,
            "sources": sources,
            "overall_score": round(overall_score, 4),
            "model_used": model_used,
            "trace_id": trace_id,
            "timestamp": datetime.utcnow().isoformat()
        }

# Example Usage
if __name__ == "__main__":
    import asyncio
    from datetime import datetime

    async def main():
        formatter = ResponseFormatter()
        
        llm_output = {"generated_text": "The capital of France is Paris. (Source: Doc_A, Page 1)", "model_used": "gpt-4"}
        retrieved_chunks = [
            {"id": "c1", "score": 0.9, "rerank_score": 0.95, "metadata": {"doc_id": "Doc_A", "page": 1, "content": "Paris is the capital of France."}},
            {"id": "c2", "score": 0.7, "rerank_score": 0.80, "metadata": {"doc_id": "Doc_B", "page": 2, "content": "Eiffel Tower is in Paris."}},
        ]
        query = "What is the capital of France?"
        trace_id = "mock-trace-123"

        formatted_response = await formatter.format_response(llm_output, retrieved_chunks, query, trace_id)
        print("\n--- Formatted Response ---")
        print(json.dumps(formatted_response, indent=2))

    asyncio.run(main())
