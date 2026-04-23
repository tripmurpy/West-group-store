from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List
from services.rag_engine import process_document
from services.llm_service import generate_chat_response

router = APIRouter()


# ──────────────────────────────────────────────────────────
# Request / Response Models
# ──────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    replies: List[str]
    sources: List[str] = []
    session_id: str


# ──────────────────────────────────────────────────────────
# Health
# ──────────────────────────────────────────────────────────

@router.get("/health")
def health_check():
    return {"status": "ok"}


# ──────────────────────────────────────────────────────────
# Chat
# ──────────────────────────────────────────────────────────

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        replies, sources = await generate_chat_response(request.message, request.session_id)
        return ChatResponse(
            replies=replies,
            sources=sources,
            session_id=request.session_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



# ──────────────────────────────────────────────────────────
# Knowledge — Single File Upload
# ──────────────────────────────────────────────────────────

ALLOWED_UPLOAD_EXTS = ('.pdf', '.txt', '.md', '.png', '.jpg', '.jpeg')

@router.post("/knowledge")
async def upload_knowledge(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(ALLOWED_UPLOAD_EXTS):
        raise HTTPException(
            status_code=400,
            detail=f"Only {', '.join(ALLOWED_UPLOAD_EXTS)} files are supported.",
        )

    try:
        content = await file.read()
        chunks_indexed = await process_document(content, file.filename)
        return {"status": "success", "chunks_indexed": chunks_indexed, "filename": file.filename}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ──────────────────────────────────────────────────────────
# Pipeline — Batch Ingestion Trigger
# ──────────────────────────────────────────────────────────

@router.post("/pipeline/ingest")
async def trigger_pipeline(force: bool = False):
    """
    Trigger the batch knowledge-base ingestion pipeline.
    Scans `pipeline-data/` for .md, .png, .jpg files and ingests them.

    Query params:
        force=true  → re-ingest everything (ignore cache)
    """
    try:
        from pipeline.ingest import run_pipeline
        summary = await run_pipeline(force=force)
        return JSONResponse(content={"status": "completed", **summary})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline error: {e}")
