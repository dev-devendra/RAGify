# backend/monitoring/metrics.py

from prometheus_client import Gauge, Counter, Histogram, generate_latest # Requires prometheus_client
from typing import Dict, Any

# Define Prometheus metrics
# Counters: for cumulative metrics that only go up (e.g., total requests, errors)
REQUESTS_TOTAL = Counter('ragify_requests_total', 'Total number of requests', ['endpoint', 'method'])
INGESTION_DOCS_TOTAL = Counter('ragify_ingestion_docs_total', 'Total documents ingested')
LLM_GENERATIONS_TOTAL = Counter('ragify_llm_generations_total', 'Total LLM generations')

# Gauges: for values that can go up and down (e.g., current active requests, queue size)
ACTIVE_REQUESTS = Gauge('ragify_active_requests', 'Number of active requests', ['endpoint'])
INGESTION_QUEUE_SIZE = Gauge('ragify_ingestion_queue_size', 'Current size of the ingestion queue')

# Histograms: for observing distributions of values (e.g., request duration, chunking time)
REQUEST_DURATION_SECONDS = Histogram('ragify_request_duration_seconds', 'Request duration in seconds', ['endpoint', 'method'])
LLM_GENERATION_DURATION_SECONDS = Histogram('ragify_llm_generation_duration_seconds', 'LLM generation duration in seconds')
RETRIEVAL_LATENCY_SECONDS = Histogram('ragify_retrieval_latency_seconds', 'Document retrieval latency in seconds')

# Example usage for demonstration
if __name__ == "__main__":
    import time

    # Increment a counter
    REQUESTS_TOTAL.labels(endpoint='/query', method='POST').inc()
    INGESTION_DOCS_TOTAL.inc(5) # Ingested 5 documents

    # Set a gauge value
    ACTIVE_REQUESTS.labels(endpoint='/query').set(3)
    INGESTION_QUEUE_SIZE.set(10)

    # Observe a histogram
    with REQUEST_DURATION_SECONDS.labels(endpoint='/query', method='POST').time():
        time.sleep(0.15) # Simulate work
    
    with LLM_GENERATION_DURATION_SECONDS.time():
        time.sleep(0.5) # Simulate LLM generation

    # You can expose these metrics via an HTTP endpoint
    # from prometheus_client import start_http_server
    # start_http_server(8000) # Start a metrics server (usually in a separate thread/process)
    # print("Prometheus metrics exposed on port 8000")
    # while True:
    #     time.sleep(1)

    print("Metrics generated (not exposed via HTTP in this example).")
    print(generate_latest().decode("utf-8"))
