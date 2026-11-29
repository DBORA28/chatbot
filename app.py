"""
FastAPI Backend for HR Knowledge Chatbot

Provides HTTP endpoints for:
- Document upload and indexing
- Query processing
- Conversation history
- Knowledge base management

Run with: uvicorn app:app --reload --port 8000
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import logging
import os
import tempfile
from datetime import datetime

# Import all components
from backend import (
    DocumentLoader,
    TextPreprocessor,
    ChunkingEngine,
    EmbeddingModel,
    VectorStore,
    Retriever,
    ContextBuilder,
    PromptBuilder,
    LLMService,
    HRKnowledgeChatbot,
)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==============================================================================
# FASTAPI APP SETUP
# ==============================================================================

app = FastAPI(
    title="HR Knowledge Chatbot API",
    description="RAG-based chatbot for HR policy questions",
    version="1.0.0"
)

# Add CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (restrict in production)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==============================================================================
# PYDANTIC MODELS (Request/Response schemas)
# ==============================================================================

class QueryRequest(BaseModel):
    """User query request"""
    query: str
    conversation_id: Optional[str] = None


class QueryResponse(BaseModel):
    """Answer response"""
    answer: str
    sources: List[Dict[str, Any]]
    confidence: float
    query: str
    chunks_used: int
    metadata: Dict[str, Any]


class UploadResponse(BaseModel):
    """Document upload response"""
    success: bool
    document_name: str
    chunks_created: int
    tokens_indexed: int
    metadata: Dict[str, Any]
    error: Optional[str] = None


class StatusResponse(BaseModel):
    """Knowledge base status"""
    ready: bool
    documents_uploaded: int
    conversation_history_length: int
    documents: List[Dict[str, Any]]


# ==============================================================================
# GLOBAL CHATBOT INSTANCE
# ==============================================================================

chatbot: Optional[HRKnowledgeChatbot] = None


def initialize_chatbot():
    """Initialize chatbot with all components (runs once at startup)."""
    global chatbot

    logger.info("Initializing HR Knowledge Chatbot...")

    try:
        # Component 1: Document Loader
        document_loader = DocumentLoader(upload_dir="hr_knowledge_chatbot/uploaded_documents")

        # Component 2: Preprocessing
        preprocessor = TextPreprocessor(preserve_structure=True)

        # Component 3: Chunking
        chunking_engine = ChunkingEngine(
            chunk_size=400,
            overlap_pct=0.15,
            break_on_sentences=True
        )

        # Component 4: Embeddings
        logger.info("Loading embedding model (first run will download ~22MB)...")
        embeddings_model = EmbeddingModel(model_name="all-MiniLM-L6-v2")

        # Component 5: Vector Store
        vector_store = VectorStore(
            collection_name="hr_documents",
            persist_dir="hr_knowledge_chatbot/knowledge_base"
        )
        vector_store.get_or_create_collection()

        # Component 6: Retriever
        retriever = Retriever(
            vector_store=vector_store,
            embeddings_model=embeddings_model,
            k=5,
            similarity_threshold=0.5
        )

        # Component 7: Context Builder
        context_builder = ContextBuilder(max_tokens=1000)

        # Component 8: Prompt Builder
        prompt_builder = PromptBuilder()

        # Component 9: LLM Service
        llm_service = LLMService(model_name="mistral")

        # Component 10: Chatbot Orchestrator
        chatbot = HRKnowledgeChatbot(
            document_loader=document_loader,
            preprocessor=preprocessor,
            chunking_engine=chunking_engine,
            embeddings_model=embeddings_model,
            vector_store=vector_store,
            retriever=retriever,
            context_builder=context_builder,
            prompt_builder=prompt_builder,
            llm_service=llm_service
        )

        logger.info("✓ Chatbot initialized successfully")

    except Exception as e:
        logger.error(f"Error initializing chatbot: {str(e)}")
        raise


# ==============================================================================
# FASTAPI ENDPOINTS
# ==============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize chatbot on startup."""
    initialize_chatbot()


@app.get("/")
async def root():
    """Root endpoint - API info."""
    return {
        "name": "HR Knowledge Chatbot API",
        "version": "1.0.0",
        "description": "RAG-based HR policy chatbot",
        "endpoints": {
            "POST /upload": "Upload and index a document",
            "POST /query": "Ask a question",
            "GET /status": "Get knowledge base status",
            "POST /clear": "Clear knowledge base"
        }
    }


@app.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and index a document.

    Theory Connection: Workflow A - Document Upload Pipeline

    Steps:
    1. Receive file
    2. Save temporarily
    3. Load and extract text (Component 1)
    4. Preprocess (Component 2)
    5. Chunk (Component 3)
    6. Create embeddings (Component 4)
    7. Store in vector DB (Component 5)

    Supported formats: PDF, DOCX, TXT
    """
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")

    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=os.path.splitext(file.filename)[1]
        ) as tmp_file:
            contents = await file.read()
            tmp_file.write(contents)
            tmp_file_path = tmp_file.name

        logger.info(f"Received file: {file.filename}")

        # Upload to chatbot (triggers full pipeline)
        result = chatbot.upload_document(tmp_file_path)

        # Clean up temp file
        os.unlink(tmp_file_path)

        if not result['success']:
            raise HTTPException(status_code=400, detail=result.get('error'))

        return UploadResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query", response_model=QueryResponse)
async def query_chatbot(request: QueryRequest):
    """
    Ask a question to the chatbot.

    Theory Connection: Workflow B - Query Processing Pipeline

    Steps:
    1. Embed question (Component 4)
    2. Retrieve relevant chunks (Component 6)
    3. Build context (Component 7)
    4. Build prompt (Component 8)
    5. Generate answer (Component 9)
    6. Format response with sources (Component 10)
    """
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")

    if not chatbot.knowledge_base_ready:
        raise HTTPException(
            status_code=400,
            detail="No documents uploaded. Please upload HR policy documents first."
        )

    try:
        logger.info(f"Processing query: {request.query}")

        # Process query through complete RAG pipeline
        response = chatbot.ask(
            query=request.query,
            conversation_id=request.conversation_id
        )

        return QueryResponse(**response)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/status", response_model=StatusResponse)
async def get_status():
    """Get knowledge base status."""
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")

    status = chatbot.get_knowledge_base_status()
    return StatusResponse(**status)


@app.post("/clear")
async def clear_knowledge_base():
    """Clear all uploaded documents."""
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")

    try:
        result = chatbot.clear_knowledge_base()
        return result
    except Exception as e:
        logger.error(f"Error clearing knowledge base: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/conversation-history")
async def get_conversation_history():
    """Get conversation history."""
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")

    return {
        "history": chatbot.conversation_history,
        "total_queries": len(chatbot.conversation_history)
    }


# ==============================================================================
# ERROR HANDLING
# ==============================================================================

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle uncaught exceptions."""
    logger.error(f"Unhandled exception: {str(exc)}")
    return {
        "error": "Internal server error",
        "detail": str(exc)
    }


if __name__ == "__main__":
    import uvicorn

    print("""
    ╔════════════════════════════════════════════════════╗
    ║   HR KNOWLEDGE CHATBOT - FastAPI Backend           ║
    ╚════════════════════════════════════════════════════╝

    Running on: http://localhost:8000
    API Docs: http://localhost:8000/docs

    Endpoints:
    - POST /upload   - Upload a document
    - POST /query    - Ask a question
    - GET /status    - Knowledge base status
    - POST /clear    - Clear knowledge base

    Components initialized:
    ✓ Document Loader
    ✓ Text Preprocessing
    ✓ Chunking Engine
    ✓ Embedding Model
    ✓ Vector Store
    ✓ Retriever
    ✓ Context Builder
    ✓ Prompt Builder
    ✓ LLM Service
    ✓ Chatbot Orchestrator
    """)

    uvicorn.run(app, host="0.0.0.0", port=8000)
