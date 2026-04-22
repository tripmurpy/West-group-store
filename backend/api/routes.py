from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List
from services.rag_engine import process_document
from services.llm_service import generate_chat_response

router = APIRouter()

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    reply: str
    sources: List[str] = []
    session_id: str

@router.get("/health")
def health_check():
    return {"status": "ok"}

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        reply, sources = await generate_chat_response(request.message, request.session_id)
        return ChatResponse(
            reply=reply,
            sources=sources,
            session_id=request.session_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/knowledge")
async def upload_knowledge(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(('.pdf', '.txt', '.png', '.jpg', '.jpeg')):
        raise HTTPException(status_code=400, detail="Only PDF, TXT, PNG, JPG, and JPEG files are supported.")
    
    try:
        content = await file.read()
        chunks_indexed = await process_document(content, file.filename)
        return {"status": "success", "chunks_indexed": chunks_indexed}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
