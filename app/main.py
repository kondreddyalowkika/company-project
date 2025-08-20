from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import uvicorn
import time
from app.rag import RAGSystem
from app.config import settings

# Initialize FastAPI app
app = FastAPI(
    title="RAG System API",
    description="A FastAPI-based RAG system with Groq integration",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG system
rag_system = RAGSystem()

# Pydantic models for request/response
class QueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = None

class Citation(BaseModel):
    filename: str
    page: Optional[int] = None
    chunk_id: int
    similarity_score: float
    content_preview: str

class QueryResponse(BaseModel):
    answer: str
    reasoning_steps: List[str]
    citations: List[Citation]
    retrieval_time_ms: int
    generation_time_ms: int
    total_time_ms: int
    query: str
    model_used: str
    confidence: str

class StatusResponse(BaseModel):
    initialized: bool
    model: str
    text_embedding_model: str
    embedding_dimension: int
    chunk_size: int
    chunk_overlap: int
    top_k_retrieval: int
    vector_db_type: str
    similarity_threshold: float
    max_tokens: int
    temperature: float
    # Optional fields that may not be present when system is not initialized
    vector_store_ready: Optional[bool] = None
    total_chunks: Optional[int] = None
    vector_store_size: Optional[int] = None

class ReloadResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    error: Optional[str] = None
    total_chunks: Optional[int] = None
    vector_store_size: Optional[int] = None

@app.on_event("startup")
async def startup_event():
    """Initialize the RAG system on startup."""
    print("🚀 Starting RAG system...")
    print("=" * 50)
    
    try:
        # Initialize RAG system
        print("📚 Loading and indexing documents...")
        if rag_system.initialize():
            print("✅ RAG system initialized successfully")
            
            # Get system status
            status = rag_system.get_system_status()
            print(f"📊 System Status:")
            print(f"  - Total chunks: {status.get('total_chunks', 0)}")
            print(f"  - Vector store size: {status.get('vector_store_size', 0)}")
            print(f"  - Model: {status.get('model', 'Unknown')}")
            print(f"  - Embedding model: {status.get('text_embedding_model', 'Unknown')}")
            
            # List available documents
            import os
            docs_path = os.path.join(os.getcwd(), "data", "documents")
            if os.path.exists(docs_path):
                txt_files = [f for f in os.listdir(docs_path) if f.endswith('.txt')]
                pdf_files = [f for f in os.listdir(docs_path) if f.endswith('.pdf')]
                print(f"📁 Documents loaded:")
                for txt_file in txt_files:
                    print(f"  - {txt_file}")
                for pdf_file in pdf_files:
                    print(f"  - {pdf_file}")
        else:
            print("❌ Failed to initialize RAG system")
            
    except Exception as e:
        print(f"❌ Error during startup: {e}")
        import traceback
        traceback.print_exc()
    
    print("=" * 50)

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "RAG System API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health", response_model=Dict[str, str])
async def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "healthy"}

@app.get("/status", response_model=StatusResponse)
async def get_status():
    """Get the current status of the RAG system."""
    return rag_system.get_system_status()

@app.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """Query the RAG system with a question."""
    try:
        if not request.query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        start_time = time.time()
        
        # Process the query
        result = rag_system.query(request.query, request.top_k)
        
        # Check for errors
        if "error" in result and result["error"]:
            raise HTTPException(status_code=500, detail=result["error"])
        
        # Calculate timing
        total_time_ms = int((time.time() - start_time) * 1000)
        
        # Convert sources to citations format
        citations = []
        for source in result.get("sources", []):
            citation = Citation(
                filename=source.get("filename", "Unknown"),
                page=source.get("estimated_page") if source.get("file_type") == "pdf" else None,
                chunk_id=source.get("chunk_id", 0),
                similarity_score=source.get("similarity_score", 0.0),
                content_preview=source.get("content_preview", "")
            )
            citations.append(citation)
        
        # Create enhanced response
        response = QueryResponse(
            answer=result.get("answer", ""),
            reasoning_steps=result.get("reasoning_steps", []),
            citations=citations,
            retrieval_time_ms=result.get("retrieval_time_ms", 0),
            generation_time_ms=result.get("generation_time_ms", 0),
            total_time_ms=total_time_ms,
            query=request.query,
            model_used=result.get("model_used", "unknown"),
            confidence=result.get("confidence", "low")
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/reload", response_model=ReloadResponse)
async def reload_documents(background_tasks: BackgroundTasks):
    """Reload documents and recreate the vector store."""
    try:
        # Add reload task to background
        background_tasks.add_task(rag_system.reload_documents)
        
        return ReloadResponse(
            success=True,
            message="Document reload started in background"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error starting document reload: {str(e)}")

@app.get("/reload/status", response_model=ReloadResponse)
async def get_reload_status():
    """Get the status of the last document reload."""
    try:
        # This is a simplified status check
        # In a real implementation, you might want to track reload progress
        status = rag_system.get_system_status()
        
        return ReloadResponse(
            success=status["initialized"],
            total_chunks=status["total_chunks"],
            vector_store_size=status["vector_store_size"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting reload status: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True
    )
