# backend/ingestion/tasks.py

import os
from typing import Any, List
from celery import Celery
from backend.ingestion.orchestrator import celery_app # Import celery_app from orchestrator
from backend.storage.document_storage import LocalDocumentStorage # Assuming local storage for tasks
from backend.preprocessing.multi_modal_parser import MultiModalParser # type: ignore
from backend.preprocessing.ocr_service import OCRService # type: ignore
from backend.embedding.embedding_service import EmbeddingService # type: ignore
from backend.vector_db.vector_store import VectorStore # type: ignore
from backend.retrieval.sparse_search import SparseSearch # type: ignore
# --- Placeholder/Dummy for other preprocessing steps ---
# In a real application, you would implement these as actual services or functions.

def text_normalize(text: str) -> str:
    # Basic normalization for now
    return text.lower().strip()

def layout_table_parse(text_content: str, file_type: str) -> dict:
    # Placeholder for more advanced layout/table parsing
    return {"layout_info": f"basic layout for {file_type}"}

def clean_text(text: str) -> str:
    # Placeholder for further text cleaning
    return text

def chunk_and_section_parse(text: str, layout_info: dict) -> list[str]:
    # Simple chunking for now
    # In production, use a more sophisticated chunking strategy (e.g., Langchain RecursiveCharacterTextSplitter)
    chunk_size = 500
    overlap = 50
    chunks = []
    for i in range(0, len(text), chunk_size - overlap):
        chunks.append(text[i:i + chunk_size])
    return [chunk for chunk in chunks if chunk.strip()]

def metadata_enrich(chunk: str, doc_id: str, page_num: int, file_type: str, layout_info: dict) -> dict:
    # Basic metadata enrichment
    return {
        "content": chunk,
        "doc_id": doc_id,
        "page": page_num,
        "block_type": "paragraph",
        "file_type": file_type,
        "timestamp": datetime.utcnow().isoformat()
    }

# Instantiate services
document_storage = LocalDocumentStorage()
multi_modal_parser = MultiModalParser()
ocr_service = OCRService()
embedding_service = EmbeddingService()
vector_store = VectorStore() # Default dimension 384 from all-MiniLM-L6-v2
sparse_search = SparseSearch()

# --- Celery Tasks ---

@celery_app.task(name='backend.ingestion.tasks.process_document_task', bind=True)
async def process_document_task(self, document_id: str, file_uri: str):
    from datetime import datetime # Import here to avoid circular dependency with celery_app
    print(f"[Celery Task] Starting processing for document {document_id} from {file_uri}")

    try:
        # Determine file type
        file_name = os.path.basename(file_uri)
        file_type = file_name.split('.')[-1].lower()
        
        # 1. Download file from object storage to a temporary location for processing
        # In a real S3/GCS setup, file_uri would be the object storage path
        # For LocalDocumentStorage, file_uri is already a local path relative to base_dir
        local_file_path = os.path.join(document_storage.base_dir, file_uri)
        print(f"[Celery Task] Processing local file: {local_file_path}")

        # 2. Multi-Modal Parsing
        parsed_content = await multi_modal_parser.parse_document(local_file_path, file_type)
        text_content = parsed_content["text_content"]
        tables = parsed_content["tables"] # Tables extracted but not yet processed into chunks explicitly

        # 3. OCR for images/scanned PDFs if multi-modal parser didn't get text
        if not text_content and file_type in ["pdf", "jpg", "jpeg", "png", "gif", "tiff"]:
            if file_type == "pdf":
                text_content = await ocr_service.process_pdf_for_ocr_text(local_file_path)
            else:
                text_content = await ocr_service.process_image_for_text(local_file_path)

        # 4. Text Normalization and Cleaning
        normalized_text = text_normalize(text_content)
        cleaned_text = clean_text(normalized_text)
        
        # 5. Layout & Table Parsing (Simplified - this would be more complex for true multi-modal understanding)
        layout_info = layout_table_parse(cleaned_text, file_type)

        # 6. Chunking and Section Parsing
        chunks = chunk_and_section_parse(cleaned_text, layout_info)

        for i, chunk in enumerate(chunks):
            # 7. Metadata Enrichment
            metadata = metadata_enrich(chunk, document_id, i + 1, file_type, layout_info) # page_num can be inferred or from layout_info
            
            # 8. Embedding Generation
            embedding = await embedding_service.embed_text(metadata["content"])

            # 9. Indexing in Vector DB and Sparse Search
            await vector_store.add_vector(embedding, metadata)
            await sparse_search.add_document(doc_id=metadata["doc_id"], content=metadata["content"])
            print(f"[Celery Task] Processed and indexed chunk {i+1} for document {document_id}")

        print(f"[Celery Task] Finished processing for document {document_id}")
        return {"document_id": document_id, "status": "PROCESSED_AND_INDEXED"}

    except Exception as e:
        print(f"[Celery Task] Error processing document {document_id}: {e}")
        self.retry(exc=e, countdown=5, max_retries=3)
        return {"document_id": document_id, "status": "FAILED", "error": str(e)}

