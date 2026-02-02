# backend/query/query_engine.py

from typing import Dict, Any, List
from backend.embedding.query_embedder import QueryEmbedder # type: ignore
from backend.retrieval.vector_search import VectorSearch # type: ignore
from backend.retrieval.sparse_search import SparseSearch # type: ignore
from backend.retrieval.result_merger import ResultMerger # type: ignore
from backend.cache.semantic_cache import SemanticCache # type: ignore
from backend.reranking.reranker_service import RerankerService # type: ignore
from backend.reranking.top_k_selector import TopKSelector # type: ignore
from backend.llm.context_builder import ContextBuilder # type: ignore
from backend.llm.generation_service import LLMGenerationService # type: ignore
from backend.response.response_formatter import ResponseFormatter # type: ignore
from backend.logging.trace_logger import TraceLogger # type: ignore
from backend.monitoring.metrics import (
    REQUESTS_TOTAL, ACTIVE_REQUESTS, REQUEST_DURATION_SECONDS,
    RETRIEVAL_LATENCY_SECONDS, LLM_GENERATION_DURATION_SECONDS
) # type: ignore
import time

class QueryEngine:
    def __init__(self):
        self.query_embedder = QueryEmbedder()
        self.vector_search = VectorSearch(dimension=self.query_embedder.model.get_sentence_embedding_dimension()) # Use dimension from embedder
        self.sparse_search = SparseSearch()
        self.result_merger = ResultMerger()
        self.semantic_cache = SemanticCache()
        self.reranker_service = RerankerService()
        self.top_k_selector = TopKSelector()
        self.context_builder = ContextBuilder()
        self.llm_generation_service = LLMGenerationService()
        self.response_formatter = ResponseFormatter()
        self.trace_logger = TraceLogger("query_engine_service")
        print("[QueryEngine] Initialized all sub-services.")

    async def process_query(self, query_text: str) -> Dict[str, Any]:
        """Orchestrates the retrieval and generation process."""
        start_time = time.time()
        REQUESTS_TOTAL.labels(endpoint='/query', method='POST').inc()
        ACTIVE_REQUESTS.labels(endpoint='/query').inc()
        
        query_span = self.trace_logger.start_trace("process_query", {"query": query_text, "event_type": "query_start"})

        try:
            with trace.use_span(query_span):
                # 1. Check Semantic Cache
                cached_response = await self.semantic_cache.get(query_text)
                if cached_response:
                    self.trace_logger.log_event("cache_hit", {"query": query_text})
                    return cached_response
                self.trace_logger.log_event("cache_miss", {"query": query_text})

                # 2. Query Embedder
                query_embedding = await self.query_embedder.embed_query(query_text)
                self.trace_logger.log_event("query_embedded", {"embedding_length": len(query_embedding)})

                # 3. Hybrid Retrieval
                retrieval_start_time = time.time()
                vector_results = await self.vector_search.search(query_embedding, top_k=10) # Get more for reranking
                sparse_results = await self.sparse_search.search(query_text, top_k=10) # Get more for reranking
                merged_results = await self.result_merger.merge_and_score(vector_results, sparse_results)
                RETRIEVAL_LATENCY_SECONDS.observe(time.time() - retrieval_start_time)
                self.trace_logger.log_event("hybrid_retrieval_completed", {"num_merged_results": len(merged_results)})

                # 4. Reranking and Top-K Selection
                reranked_chunks = await self.reranker_service.rerank(query_text, merged_results, top_n=5)
                top_k_chunks = await self.top_k_selector.select_top_k(reranked_chunks, k=3)
                self.trace_logger.log_event("reranking_and_topk_selected", {"num_top_k_chunks": len(top_k_chunks)})

                # 5. Context Builder
                context = await self.context_builder.build_context(top_k_chunks)
                self.trace_logger.log_event("context_built", {"context_length": len(context)})

                # 6. LLM Generation
                llm_start_time = time.time()
                llm_output = await self.llm_generation_service.generate_response(query_text, context)
                LLM_GENERATION_DURATION_SECONDS.observe(time.time() - llm_start_time)
                LLM_GENERATIONS_TOTAL.inc()
                self.trace_logger.log_event("llm_generation_completed", {"model": llm_output.get("model_used")})

                # 7. Response Formatter
                final_response = await self.response_formatter.format_response(llm_output, top_k_chunks, query_text, query_span.context.trace_id)
                self.trace_logger.log_event("response_formatted", {"answer_length": len(final_response.get("answer", ""))})

                # 8. Store in Semantic Cache
                await self.semantic_cache.set(query_text, final_response)

                return final_response

        except Exception as e:
            self.trace_logger.log_event("query_failed", {"error": str(e)})
            raise e
        finally:
            ACTIVE_REQUESTS.labels(endpoint='/query').dec()
            REQUEST_DURATION_SECONDS.labels(endpoint='/query', method='POST').observe(time.time() - start_time)
            self.trace_logger.end_trace(query_span, {"event_type": "query_end", "duration_seconds": (time.time() - start_time)})

# Example Usage
if __name__ == "__main__":
    import asyncio
    import json

    async def main():
        query_engine = QueryEngine()
        response = await query_engine.process_query("What are the benefits of RAG?")
        print("\n--- Final Response from QueryEngine ---")
        print(json.dumps(response, indent=2))

        print("\n--- Second Query to test cache ---")
        response_cached = await query_engine.process_query("What are the benefits of RAG?")
        print("\n--- Final Response from QueryEngine (Cached) ---")
        print(json.dumps(response_cached, indent=2))

    asyncio.run(main())
