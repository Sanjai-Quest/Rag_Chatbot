"""Main FastAPI application for the enterprise chatbot."""
import asyncio
import secrets
from typing import Optional
from datetime import datetime, timedelta
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, Header, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from loguru import logger

from config import settings
from security import security_manager
from rag_engine import get_rag_engine
from cache_manager import cache_manager
from queue_manager import queue_manager


# Configure logging
logger.add(
    settings.log_file,
    rotation="500 MB",
    retention="30 days",
    level=settings.log_level,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
)


# Pydantic models
class SessionCreateRequest(BaseModel):
    user_id: str = Field(..., description="Unique user identifier")
    require_2fa: bool = Field(True, description="Whether to require 2FA")


class Verify2FARequest(BaseModel):
    session_id: str = Field(..., description="Session ID")
    code: str = Field(..., description="6-digit 2FA code")


class ChatRequest(BaseModel):
    query: str = Field(..., description="User query", max_length=1000)
    category: Optional[str] = Field(None, description="Query category (hr, it, general)")


class ChatResponse(BaseModel):
    request_id: str
    query: str
    answer: str
    sources: list
    category: str
    processing_time: float
    cached: bool = False


class SessionResponse(BaseModel):
    session_id: str
    user_id: str
    requires_2fa: bool
    two_fa_code: Optional[str] = None  # Only for demo purposes


class ErrorResponse(BaseModel):
    error: str
    message: str
    timestamp: str


# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    logger.info("Starting Enterprise Chatbot Application...")
    
    # Initialize RAG engine
    try:
        get_rag_engine()
        logger.info("RAG Engine initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize RAG Engine: {e}")
    
    yield
    
    # Cleanup
    logger.info("Shutting down Enterprise Chatbot Application...")
    cache_manager.clear()


# Create FastAPI app
app = FastAPI(
    title="Enterprise Assistant Chatbot",
    description="Intelligent chatbot for public sector organization",
    version="1.0.0",
    lifespan=lifespan
)


# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")


# Dependency: Verify session
async def verify_session(session_id: Optional[str] = Header(None, alias="X-Session-ID")):
    """Verify user session from header."""
    if not session_id:
        raise HTTPException(status_code=401, detail="Session ID required")
    
    if not security_manager.validate_session(session_id):
        raise HTTPException(status_code=401, detail="Invalid or unverified session")
    
    return session_id


# Routes

@app.get("/")
async def root():
    """Root endpoint - serves simple interface."""
    return FileResponse("static/simple.html")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "queue_status": queue_manager.get_queue_status()
    }


@app.post("/auth/session", response_model=SessionResponse)
async def create_session(request: SessionCreateRequest):
    """Create a new user session with optional 2FA."""
    try:
        session_data = security_manager.create_session(
            user_id=request.user_id,
            require_2fa=request.require_2fa
        )
        
        response = SessionResponse(
            session_id=session_data["session_id"],
            user_id=session_data["user_id"],
            requires_2fa=request.require_2fa and settings.enable_2fa,
            two_fa_code=session_data.get("2fa_code")  # Remove in production
        )
        
        logger.info(f"Session created for user: {request.user_id}")
        return response
    
    except Exception as e:
        logger.error(f"Error creating session: {e}")
        raise HTTPException(status_code=500, detail="Failed to create session")


@app.post("/auth/verify-2fa")
async def verify_2fa(request: Verify2FARequest):
    """Verify 2FA code for a session."""
    try:
        is_valid = security_manager.verify_2fa_code(
            session_id=request.session_id,
            provided_code=request.code
        )
        
        if is_valid:
            logger.info(f"2FA verified for session: {request.session_id}")
            return {"status": "verified", "message": "2FA verification successful"}
        else:
            logger.warning(f"2FA verification failed for session: {request.session_id}")
            raise HTTPException(status_code=401, detail="Invalid 2FA code")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error verifying 2FA: {e}")
        raise HTTPException(status_code=500, detail="2FA verification failed")


@app.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    background_tasks: BackgroundTasks,
    session_id: str = Depends(verify_session)
):
    """Process chat query with RAG."""
    request_id = secrets.token_urlsafe(8)
    start_time = datetime.utcnow()
    
    try:
        # Content filtering - check for inappropriate content
        filter_result = security_manager.filter_inappropriate_content(request.query)
        
        if not filter_result["is_safe"]:
            logger.warning(f"Inappropriate content detected in request {request_id}")
            raise HTTPException(
                status_code=400,
                detail=filter_result["message"]
            )
        
        # Check cache first
        cached_response = cache_manager.get(request.query)
        if cached_response:
            logger.info(f"Returning cached response for request {request_id}")
            return ChatResponse(
                request_id=request_id,
                cached=True,
                **cached_response
            )
        
        # Check queue status
        queue_status = queue_manager.get_queue_status()
        if queue_status['queued_requests'] > 10:
            wait_time = queue_manager.estimate_wait_time()
            logger.warning(f"Queue full, estimated wait time: {wait_time}s")
            raise HTTPException(
                status_code=503,
                detail=f"Service busy. Estimated wait time: {wait_time:.0f} seconds"
            )
        
        # Process query with timeout
        async def process_query_task():
            rag_engine = get_rag_engine()
            result = await rag_engine.process_query(
                query=request.query,
                category=request.category
            )
            return result
        
        try:
            result = await asyncio.wait_for(
                queue_manager.process_request(
                    request_id,
                    process_query_task
                ),
                timeout=settings.response_timeout_seconds
            )
        except asyncio.TimeoutError:
            logger.error(f"Request {request_id} timed out")
            raise HTTPException(
                status_code=504,
                detail=f"Request timeout ({settings.response_timeout_seconds}s)"
            )
        
        # Mask sensitive information in response
        result['answer'] = security_manager.mask_sensitive_info(result['answer'])
        
        # Cache the response
        cache_data = {
            'query': result['query'],
            'answer': result['answer'],
            'sources': result['sources'],
            'category': result['category'],
            'processing_time': result['processing_time']
        }
        cache_manager.set(request.query, cache_data)
        
        # Log interaction in background
        background_tasks.add_task(
            security_manager.log_interaction,
            session_id=session_id,
            query=request.query,
            response=result['answer'],
            metadata={
                'request_id': request_id,
                'processing_time': result['processing_time'],
                'category': result['category']
            }
        )
        
        response = ChatResponse(
            request_id=request_id,
            **cache_data
        )
        
        logger.info(f"Request {request_id} completed in {result['processing_time']:.2f}s")
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing request {request_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="An error occurred processing your request"
        )


@app.get("/queue/status")
async def get_queue_status(session_id: str = Depends(verify_session)):
    """Get current queue status."""
    return queue_manager.get_queue_status()


@app.post("/cache/clear")
async def clear_cache(session_id: str = Depends(verify_session)):
    """Clear response cache (admin only)."""
    cache_manager.clear()
    return {"status": "success", "message": "Cache cleared"}


@app.get("/stats")
async def get_stats(session_id: str = Depends(verify_session)):
    """Get system statistics."""
    return {
        "queue_status": queue_manager.get_queue_status(),
        "cache_size": len(cache_manager.cache),
        "active_sessions": len(security_manager.active_sessions),
        "timestamp": datetime.utcnow().isoformat()
    }


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=exc.detail,
            message=str(exc.detail),
            timestamp=datetime.utcnow().isoformat()
        ).dict()
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal Server Error",
            message="An unexpected error occurred",
            timestamp=datetime.utcnow().isoformat()
        ).dict()
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
