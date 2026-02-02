# backend/api/main.py

from fastapi import FastAPI, Depends, Request, UploadFile, File, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from backend.api.middleware import auth_middleware, rbac_middleware # type: ignore
from backend.ingestion.orchestrator import IngestionOrchestrator # type: ignore
from backend.api.dependencies import get_ingestion_orchestrator, get_query_engine # type: ignore
from backend.query.query_engine import QueryEngine # type: ignore
from typing import Optional
import uuid
import os

app = FastAPI(title="RAGify API", version="0.1.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Adjust this in production to your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Apply Auth Middleware globally (or selectively using Depends)
@app.middleware("http")
async def apply_auth_middleware(request: Request, call_next):
    return await auth_middleware(request, call_next)

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post("/ingest", dependencies=[Depends(lambda request: rbac_middleware(request, None, ["admin", "uploader"]))])
async def ingest_document(
    file: UploadFile = File(...),
    orchestrator: IngestionOrchestrator = Depends(get_ingestion_orchestrator)
):
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No file name provided.")

    # Generate a unique document ID
    document_id = str(uuid.uuid4())
    
    # Save the uploaded file temporarily
    temp_file_path = f"/tmp/{document_id}_{file.filename}"
    with open(temp_file_path, "wb") as f:
        f.write(await file.read())
    
    try:
        result = await orchestrator.ingest_document(temp_file_path, document_id)
        return JSONResponse(status_code=status.HTTP_202_ACCEPTED, content=result)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Ingestion failed: {e}")
    finally:
        # Clean up the temporary file
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@app.post("/query")
async def query_rag(
    query: dict, # Expects {"query": "your question"}
    query_engine: QueryEngine = Depends(get_query_engine)
):
    user_query = query.get("query")
    if not user_query:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Query text is required.")

    try:
        response = await query_engine.process_query(user_query)
        return JSONResponse(status_code=status.HTTP_200_OK, content=response)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Query failed: {e}")
