# backend/ingestion/orchestrator.py

from typing import List, Dict, Any
from celery import Celery
from backend.storage.document_storage import DocumentStorage, LocalDocumentStorage

# Configure Celery (for simplicity, using a local broker for development)
# In production, use RabbitMQ, Redis, or a managed service
celery_app = Celery(
    "ingestion_orchestrator",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0"
)

# Assuming a local storage for now

class IngestionOrchestrator:
    def __init__(self, storage: DocumentStorage):
        self.storage = storage

    async def ingest_document(self, file_path: str, document_id: str) -> Dict[str, Any]:
        """Starts the document ingestion workflow."""
        print(f"Starting ingestion for document_id: {document_id} from {file_path}")

        # 1. Upload to Object Storage
        blob_name = f"raw/{document_id}/{os.path.basename(file_path)}"
        uploaded_uri = await self.storage.upload_file(file_path, blob_name)
        print(f"Uploaded {file_path} to {uploaded_uri}")

        # 2. Trigger asynchronous preprocessing tasks (Celery tasks)
        # This is where you'd chain or group tasks together
        task_result = celery_app.send_task('backend.ingestion.tasks.process_document_task', 
                                         args=[document_id, uploaded_uri])
        
        return {"document_id": document_id, "status": "INGESTION_STARTED", "task_id": task_result.id}

# Example Usage (requires a running Redis server and Celery worker)
if __name__ == "__main__":
    import asyncio
    import os

    # Make sure to run Redis: `redis-server`
    # Make sure to run Celery worker: `celery -A backend.ingestion.orchestrator worker -l info`

    async def run_ingestion_example():
        orchestrator = IngestionOrchestrator(LocalDocumentStorage())

        # Create a dummy file
        dummy_file_path = "./sample_doc_for_ingestion.pdf"
        with open(dummy_file_path, "w") as f:
            f.write("This is a sample PDF content for ingestion.") # Not a real PDF, but for demo

        doc_id = "doc_123"
        result = await orchestrator.ingest_document(dummy_file_path, doc_id)
        print(f"Ingestion initiated: {result}")

        # In a real scenario, you'd query Celery to check task status
        # task = celery_app.AsyncResult(result["task_id"])
        # print(f"Task status: {task.state}")

        # Clean up
        os.remove(dummy_file_path)
        await document_storage.delete_file(f"raw/{doc_id}/{os.path.basename(dummy_file_path)}")

    asyncio.run(run_ingestion_example())
