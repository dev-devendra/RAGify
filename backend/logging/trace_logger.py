# backend/logging/trace_logger.py

import logging
from typing import Dict, Any, Optional
import json
import uuid
from datetime import datetime
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor
from opentelemetry.exporter.jaeger.proto.grpc import JaegerExporter # For Jaeger integration
from opentelemetry.sdk.resources import Resource # To tag traces with service name

# Configure a basic logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("ragify_trace_logger")

class TraceLogger:
    def __init__(self, service_name: str = "ragify_app"):
        self.service_name = service_name
        # Configure OpenTelemetry Tracer
        resource = Resource.create({"service.name": self.service_name})
        provider = TracerProvider(resource=resource)
        # For console output (development)
        processor = SimpleSpanProcessor(ConsoleSpanExporter())
        provider.add_span_processor(processor)
        
        # For Jaeger (production) - uncomment and configure if Jaeger collector is running
        # jaeger_exporter = JaegerExporter(
        #     agent_host_name="localhost",
        #     agent_port=6831,
        # )
        # jaeger_processor = SimpleSpanProcessor(jaeger_exporter)
        # provider.add_span_processor(jaeger_processor)

        trace.set_tracer_provider(provider)
        self.tracer = trace.get_tracer(__name__)
        print(f"[TraceLogger] Initialized OpenTelemetry Tracer for service: {service_name}")

    def log_event(self, event_name: str, payload: Dict[str, Any]):
        """Adds an event to the current active OpenTelemetry span."""
        current_span = trace.get_current_span()
        if current_span.is_recording():
            current_span.add_event(event_name, attributes=payload)
            logger.info(f"[TraceLogger] Event '{event_name}' added to span.")
        else:
            logger.warning(f"[TraceLogger] No active span to record event '{event_name}'. Logging as regular event.")
            log_entry = {"timestamp": datetime.utcnow().isoformat(), "service": self.service_name, "event": event_name, "payload": payload}
            logger.info(json.dumps(log_entry))

    def start_trace(self, operation_name: str, initial_payload: Dict[str, Any]) -> Any: # Returns a Span object
        """Starts a new OpenTelemetry span and returns it."""
        span = self.tracer.start_span(operation_name)
        with trace.use_span(span, end_on_exit=False):
            for key, value in initial_payload.items():
                span.set_attribute(key, value)
            logger.info(f"[TraceLogger] Started span '{operation_name}' with trace_id: {span.context.trace_id}.")
            return span

    def end_trace(self, span: Any, final_payload: Dict[str, Any]):
        """Ends an OpenTelemetry span, adding final attributes."""
        with trace.use_span(span, end_on_exit=False):
            for key, value in final_payload.items():
                span.set_attribute(key, value)
            span.end()
            logger.info(f"[TraceLogger] Ended span for trace_id: {span.context.trace_id}.")

# Example Usage
if __name__ == "__main__":
    from datetime import datetime
    from typing import Optional
    import asyncio

    async def main():
        trace_logger = TraceLogger("query_service")

        # Start a new query trace
        query_text = "How does RAG work?"
        trace_id = trace_logger.start_trace({"query": query_text, "user_id": "user_abc"})

        # Log intermediate steps
        trace_logger.log_event("query_embedding", {"query_vector_length": 768}, trace_id)
        trace_logger.log_event("retrieval_success", {"num_chunks": 5, "latency_ms": 120}, trace_id)
        trace_logger.log_event("llm_call", {"model": "gpt-4", "prompt_tokens": 500}, trace_id)

        # End the trace with the final response
        final_response = {"answer": "RAG combines retrieval and generation.", "sources": []}
        trace_logger.end_trace(trace_id, {"final_response": final_response, "latency_ms": 750})

    asyncio.run(main())
