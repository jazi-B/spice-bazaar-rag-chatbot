import os
import logging
from typing import List, Dict, Any
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.config import settings
from backend.ingestion.ingest import run_ingestion_pipeline, get_vector_store
from backend.rag.query import query_restaurant_bot

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Clean, production-ready FastAPI backend for 14th Street Pizza Chatbot.",
    version="1.0.0"
)

# Enable CORS for frontend interactions
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request validation schemas
class ChatRequest(BaseModel):
    question: str = Field(..., description="The customer's question")

@app.get("/health")
def health_endpoint():
    """Returns the operational status, database statistics, and credentials configuration."""
    try:
        # Check database health
        store = get_vector_store()
        col = store._collection
        count = col.count() if col else 0
        
        # Verify credential presence
        api_key = settings.GOOGLE_API_KEY or os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
        has_key = bool(api_key)
        
        # Check which knowledge base file is available
        pdf_exists = os.path.exists(settings.RESTAURANT_PDF_PATH)
        txt_exists = os.path.exists(settings.RESTAURANT_TXT_PATH)
        
        return {
            "status": "healthy",
            "database_ready": True,
            "document_count": count,
            "api_key_configured": has_key,
            "knowledge_base_files": {
                "restaurant.pdf": pdf_exists,
                "restaurant.txt": txt_exists
            }
        }
    except Exception as e:
        logger.exception("Health check failed.")
        return {
            "status": "unhealthy",
            "error": str(e)
        }

@app.post("/ingest")
async def ingest_endpoint():
    """Triggers the hash-checked ingestion pipeline to index restaurant information."""
    logger.info("Manual ingestion request received.")
    try:
        result = run_ingestion_pipeline(force=False)
        if result["status"] == "error":
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result["message"]
            )
        return result
    except Exception as e:
        logger.exception("Ingestion endpoint execution failed.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ingestion failed: {e}"
        )

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """Processes queries using the LangChain RAG pipeline and returns the AI response."""
    logger.info(f"Chat request received: '{request.question}'")
    
    if not request.question.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question cannot be empty."
        )
        
    try:
        result = query_restaurant_bot(request.question)
        if result["status"] == "error":
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result["answer"]
            )
        return result
    except Exception as e:
        logger.exception("Chat endpoint execution failed.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat processing failed: {e}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
