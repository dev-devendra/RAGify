# backend/api/dependencies.py

from backend.storage.document_storage import LocalDocumentStorage
from backend.ingestion.orchestrator import IngestionOrchestrator

def get_document_storage():
    return LocalDocumentStorage()

def get_ingestion_orchestrator():
    return IngestionOrchestrator(get_document_storage())

def get_query_engine():
    from backend.query.query_engine import QueryEngine # Deferred import to avoid circular dependencies
    return QueryEngine()
