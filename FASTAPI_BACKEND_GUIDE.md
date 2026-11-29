# FastAPI Backend - Complete Implementation Guide

## Table of Contents
1. [What is FastAPI](#what-is-fastapi)
2. [Architecture Overview](#architecture-overview)
3. [The 6 Endpoints Explained](#the-6-endpoints-explained)
4. [Data Models (Pydantic)](#data-models-pydantic)
5. [Request/Response Flow](#requestresponse-flow)
6. [Error Handling](#error-handling)
7. [Practical Usage Examples](#practical-usage-examples)
8. [Running & Testing](#running--testing)

---

## What is FastAPI

FastAPI is a modern Python web framework for building REST APIs. 

**Key Features:**
- **Fast**: One of the fastest Python frameworks
- **Easy**: Easy to learn and use
- **Automatic Documentation**: Auto-generates API docs (Swagger UI)
- **Type Hints**: Built-in validation using Python type hints
- **Async**: Supports async/await for concurrent operations
- **Production Ready**: Used by companies like Uber, Netflix

**Why FastAPI for this project?**
- Fast performance for chatbot responses
- Automatic API documentation (great for learning)
- Built-in request validation
- Async support for concurrent requests
- Simple to understand and modify

---

## Architecture Overview

### How the Backend Works

```
┌──────────────────────────────────────────────────────┐
│                   CLIENT (Browser/API)               │
│                 (Streamlit or cURL)                  │
└───────────────────┬──────────────────────────────────┘
                    │
                    ↓ HTTP Request
        ┌───────────────────────────┐
        │   FASTAPI SERVER          │
        │   (app.py)                │
        ├───────────────────────────┤
        │  Route Handler (endpoint) │
        │  - Parse request          │
        │  - Validate data          │
        │  - Call business logic    │
        │  - Build response         │
        └───────────┬───────────────┘
                    │
                    ↓
        ┌───────────────────────────┐
        │  BUSINESS LOGIC           │
        │  (backend/ components)    │
        │  - Document loading       │
        │  - Chunking               │
        │  - Embeddings             │
        │  - Vector search          │
        │  - LLM inference          │
        └───────────┬───────────────┘
                    │
                    ↓ HTTP Response
┌──────────────────────────────────────────────────────┐
│          CLIENT RECEIVES RESPONSE                    │
│        (JSON with answer, sources, etc.)             │
└──────────────────────────────────────────────────────┘
```

### Request Lifecycle

```
1. CLIENT SENDS REQUEST
   POST /query HTTP/1.1
   Content-Type: application/json
   
   {"query": "How many leaves?"}

2. FASTAPI RECEIVES & ROUTES
   - Matches request path to endpoint function
   - Validates request using Pydantic model
   - Type-checks the data

3. ENDPOINT FUNCTION EXECUTES
   - Receives validated data
   - Calls chatbot business logic
   - Catches errors
   - Builds response

4. RESPONSE SENT TO CLIENT
   HTTP/1.1 200 OK
   Content-Type: application/json
   
   {
     "answer": "...",
     "sources": [...],
     "confidence": 0.93
   }
```

---

## The 6 Endpoints Explained

### **Endpoint 1: GET / (Root)**

**Purpose**: API information and health check

**Endpoint Details:**
```python
@app.get("/")
async def root():
    """Root endpoint - API info."""
    return {
        "name": "HR Knowledge Chatbot API",
        "version": "1.0.0",
        "description": "RAG-based HR policy chatbot",
        "endpoints": {...}
    }
```

**When to Use:**
- Check if API is running
- Get API information
- Health check

**How it Works:**
1. Client makes GET request to `http://localhost:8000/`
2. No parameters needed
3. Server returns JSON with API info

**Request:**
```bash
curl http://localhost:8000/
```

**Response:**
```json
{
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
```

**Success Indicators:**
- Status Code: 200 OK
- Returns valid JSON
- API information is correct

---

### **Endpoint 2: POST /upload (Document Upload)**

**Purpose**: Upload and index an HR policy document

**Endpoint Details:**
```python
@app.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload and index a document."""
    # 1. Save file temporarily
    # 2. Load & extract text (Component 1)
    # 3. Preprocess (Component 2)
    # 4. Chunk (Component 3)
    # 5. Create embeddings (Component 4)
    # 6. Store in vector DB (Component 5)
    return result
```

**Theory Connection:**
This endpoint implements **Workflow A: Document Upload Pipeline** from the theory

**Request Details:**

| Field | Type | Description |
|-------|------|-------------|
| file | UploadFile | Document file (PDF, DOCX, TXT) |

**How it Works (Step-by-Step):**

```
Step 1: CLIENT SENDS REQUEST
  POST /upload
  Content-Type: multipart/form-data
  
  [File data: HR_Policy.pdf]

Step 2: FASTAPI RECEIVES
  - Receives file bytes
  - Validates file exists
  - Saves to temporary location

Step 3: COMPONENT 1: DOCUMENT LOADER
  document_loader.load_file(file_path)
  ↓
  Returns: {
    "success": true,
    "text": "Raw extracted text...",
    "pages": 20,
    "file_type": "pdf"
  }

Step 4: COMPONENT 2: PREPROCESSING
  preprocessor.preprocess(raw_text)
  ↓
  Returns: "Cleaned text..."

Step 5: COMPONENT 3: CHUNKING
  chunking_engine.chunk(cleaned_text)
  ↓
  Returns: [
    {"text": "chunk 1...", "word_count": 410},
    {"text": "chunk 2...", "word_count": 405},
    ...
    {"text": "chunk 47...", "word_count": 390}
  ]

Step 6: COMPONENTS 4-5: EMBED & STORE
  embeddings_model.embed_texts(chunks)
  vector_store.add_documents(chunks)
  ↓
  Returns: Number of chunks stored

Step 7: RESPONSE SENT
  HTTP/1.1 200 OK
  
  {
    "success": true,
    "document_name": "HR_Policy",
    "chunks_created": 47,
    "tokens_indexed": 7234
  }
```

**Practical Usage:**

**Using cURL:**
```bash
curl -X POST \
  -F "file=@/path/to/HR_Policy.pdf" \
  http://localhost:8000/upload
```

**Using Python requests:**
```python
import requests

files = {"file": open("HR_Policy.pdf", "rb")}
response = requests.post(
    "http://localhost:8000/upload",
    files=files
)

print(response.json())
# Output:
# {
#   "success": true,
#   "document_name": "HR_Policy",
#   "chunks_created": 47,
#   "tokens_indexed": 7234,
#   "metadata": {"pages": 20, "file_type": "pdf"}
# }
```

**Using Streamlit (Already implemented):**
```python
uploaded_file = st.file_uploader("Choose a file")
if uploaded_file:
    files = {"file": (uploaded_file.name, uploaded_file)}
    response = requests.post(
        "http://localhost:8000/upload",
        files=files
    )
```

**Response Model (Pydantic):**
```python
class UploadResponse(BaseModel):
    success: bool
    document_name: str
    chunks_created: int
    tokens_indexed: int
    metadata: Dict[str, Any]
    error: Optional[str] = None
```

**What Happens Inside:**
```python
# Step-by-step code flow in app.py

@app.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    
    # 1. Save temporarily
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        contents = await file.read()  # Read file bytes
        tmp.write(contents)
        tmp_file_path = tmp.name
    
    # 2. Call chatbot (which calls all components)
    result = chatbot.upload_document(tmp_file_path)
    
    # 3. Inside chatbot.upload_document():
    #    - DocumentLoader.load_file()
    #    - TextPreprocessor.preprocess()
    #    - ChunkingEngine.chunk()
    #    - EmbeddingModel.embed_texts()
    #    - VectorStore.add_documents()
    
    # 4. Clean up temp file
    os.unlink(tmp_file_path)
    
    # 5. Return response
    return UploadResponse(**result)
```

**Error Handling:**
```python
# If document is too large
if file_size_mb > 50:
    raise HTTPException(
        status_code=400,
        detail="File too large (max 50MB)"
    )

# If upload fails
if not result['success']:
    raise HTTPException(
        status_code=400,
        detail=result.get('error')
    )
```

**Success Indicators:**
- Status Code: 200 OK
- `"success": true`
- Chunks created: 40-100 (depending on document)
- Tokens indexed: > 1000

---

### **Endpoint 3: POST /query (Ask Question)**

**Purpose**: Process user query and get grounded answer

**Endpoint Details:**
```python
@app.post("/query", response_model=QueryResponse)
async def query_chatbot(request: QueryRequest):
    """Ask a question to the chatbot."""
    # 1. Embed query (Component 4)
    # 2. Retrieve chunks (Component 6)
    # 3. Build context (Component 7)
    # 4. Build prompt (Component 8)
    # 5. Generate answer (Component 9)
    # 6. Format response (Component 10)
    return response
```

**Theory Connection:**
This endpoint implements **Workflow B: Query Processing Pipeline**

**Request Details:**

```python
class QueryRequest(BaseModel):
    query: str                          # User's question
    conversation_id: Optional[str] = None  # Track conversation
```

**How it Works (Step-by-Step):**

```
Step 1: CLIENT SENDS QUERY
  POST /query
  Content-Type: application/json
  
  {
    "query": "How many annual leaves do I get?",
    "conversation_id": "conv_123"
  }

Step 2: FASTAPI VALIDATES
  - Checks query is not empty
  - Validates against QueryRequest model
  - Type-checks all fields

Step 3: COMPONENT 4: EMBED QUERY
  query_embedding = embeddings_model.embed_text(query)
  ↓
  Returns: [0.123, -0.456, 0.789, ... 384 values]

Step 4: COMPONENT 6: RETRIEVE
  retrieval_result = retriever.retrieve(query, k=5)
  ↓
  Returns: {
    "chunks": [
      {
        "id": "chunk_3",
        "text": "Employees are entitled to 20 annual leaves...",
        "similarity": 0.945,
        "metadata": {...}
      },
      ...
    ],
    "confidence": 0.93
  }

Step 5: COMPONENT 7: BUILD CONTEXT
  context = context_builder.build(retrieval_result)
  ↓
  Returns: {
    "context": "---COMPANY KNOWLEDGE BASE---\n[chunk 1]\n[chunk 2]...",
    "chunks_used": 4,
    "token_estimate": 850
  }

Step 6: COMPONENT 8: BUILD PROMPT
  prompt_data = prompt_builder.build(context, query)
  ↓
  Returns: {
    "full_prompt": "System instructions\nContext\nQuestion",
    "metadata": {...}
  }

Step 7: COMPONENT 9: GENERATE ANSWER
  generation_result = llm_service.generate(full_prompt)
  ↓
  Returns: {
    "response": "Based on the company policy, you get 20 annual leaves...",
    "tokens_generated": 47,
    "stop_reason": "stop"
  }

Step 8: COMPONENT 10: FORMAT RESPONSE
  response = chatbot.ask(query)
  ↓
  Returns: {
    "answer": "Based on...",
    "sources": [{...}],
    "confidence": 0.93,
    "chunks_used": 4
  }

Step 9: RESPONSE SENT
  HTTP/1.1 200 OK
  
  {
    "answer": "Based on the company policy...",
    "sources": [
      {
        "document": "HR_Policy.pdf",
        "relevance": 0.945,
        "text": "Employees are entitled to 20..."
      }
    ],
    "confidence": 0.93
  }
```

**Practical Usage:**

**Using cURL:**
```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "How many annual leaves do I get?"}' \
  http://localhost:8000/query
```

**Using Python:**
```python
import requests
import json

payload = {
    "query": "How many annual leaves do I get?",
    "conversation_id": "conv_123"
}

response = requests.post(
    "http://localhost:8000/query",
    json=payload,
    timeout=60  # LLM can take time
)

data = response.json()
print(f"Answer: {data['answer']}")
print(f"Confidence: {data['confidence']}")
print(f"Chunks used: {data['chunks_used']}")

for source in data['sources']:
    print(f"Source: {source['document']} ({int(source['relevance']*100)}%)")
    print(f"  {source['text'][:100]}...")
```

**Using Streamlit (Already implemented):**
```python
user_question = st.text_input("Your question:")

if user_question:
    with st.spinner("Processing..."):
        response = query_chatbot(
            QueryRequest(query=user_question)
        )
    
    st.write(f"**Answer:** {response['answer']}")
    st.metric("Confidence", f"{response['confidence']:.0%}")
    
    for source in response['sources']:
        st.info(f"📄 {source['document']}: {source['text']}")
```

**Response Model:**
```python
class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    confidence: float
    query: str
    chunks_used: int
    metadata: Dict[str, Any]
```

**Internal Code Flow:**

```python
@app.post("/query", response_model=QueryResponse)
async def query_chatbot(request: QueryRequest):
    
    # 1. Validate knowledge base
    if not chatbot.knowledge_base_ready:
        raise HTTPException(
            status_code=400,
            detail="Upload documents first"
        )
    
    # 2. Call chatbot (which calls all components)
    response = chatbot.ask(
        query=request.query,
        conversation_id=request.conversation_id
    )
    
    # 3. Inside chatbot.ask():
    #    retrieval_result = retriever.retrieve(query)
    #    context = context_builder.build(retrieval_result)
    #    prompt_data = prompt_builder.build(context, query)
    #    generation_result = llm_service.generate(prompt)
    #    return formatted_response
    
    # 4. Validate response
    if response.get('error'):
        raise HTTPException(status_code=500, detail=response['error'])
    
    # 5. Return response
    return QueryResponse(**response)
```

**Error Handling:**

```python
# Knowledge base not ready
HTTPException(400, "No documents uploaded")

# LLM timeout
HTTPException(500, "LLM inference timeout")

# Invalid query
HTTPException(400, "Query cannot be empty")

# Server error
HTTPException(500, str(e))
```

**Success Indicators:**
- Status Code: 200 OK
- `"confidence"` > 0.5 (good retrieval)
- `"chunks_used"` >= 1
- `"sources"` list not empty

**Example Response (Good Query):**
```json
{
  "answer": "Based on the company policy, you are entitled to 20 annual leaves per fiscal year. Unused leaves can carry over up to 5 days max to the next year.",
  "sources": [
    {
      "document": "SAMPLE_HR_POLICY_2024.txt",
      "page": 3,
      "section": "ANNUAL LEAVE POLICY",
      "relevance": 0.945,
      "text": "Employees are entitled to 20 annual leaves per fiscal year..."
    }
  ],
  "confidence": 0.93,
  "query": "How many annual leaves do I get?",
  "chunks_used": 4,
  "metadata": {
    "retrieval_confidence": 0.93,
    "best_match_score": 0.945,
    "tokens_generated": 47,
    "model": "mistral"
  }
}
```

**Example Response (Missing Information):**
```json
{
  "answer": "I cannot find information about cryptocurrency investment policy in the available company documents. For this question, please contact the Finance or HR department directly.",
  "sources": [],
  "confidence": 0.0,
  "query": "What is the cryptocurrency investment policy?",
  "chunks_used": 0,
  "metadata": {
    "retrieval_confidence": 0.0,
    "best_match_score": 0.31,
    "tokens_generated": 25,
    "model": "mistral"
  }
}
```

---

### **Endpoint 4: GET /status (Knowledge Base Status)**

**Purpose**: Check knowledge base status and document list

**Endpoint Details:**
```python
@app.get("/status", response_model=StatusResponse)
async def get_status():
    """Get knowledge base status."""
    return chatbot.get_knowledge_base_status()
```

**When to Use:**
- Check if documents are uploaded
- Get document list
- Monitor indexing progress
- Verify knowledge base readiness

**Practical Usage:**

**Using cURL:**
```bash
curl http://localhost:8000/status
```

**Using Python:**
```python
response = requests.get("http://localhost:8000/status")
status = response.json()

print(f"Ready: {status['ready']}")
print(f"Documents: {status['documents_uploaded']}")
print(f"Queries: {status['conversation_history_length']}")

for doc in status['documents']:
    print(f"  - {doc['name']}: {doc['chunks']} chunks")
```

**Response:**
```json
{
  "ready": true,
  "documents_uploaded": 1,
  "documents": [
    {
      "name": "SAMPLE_HR_POLICY_2024",
      "chunks": 47,
      "uploaded_at": "2024-11-28T10:30:45.123456",
      "metadata": {"pages": 20, "source_type": "txt"}
    }
  ],
  "conversation_history_length": 5
}
```

---

### **Endpoint 5: POST /clear (Clear Knowledge Base)**

**Purpose**: Delete all uploaded documents and start fresh

**Endpoint Details:**
```python
@app.post("/clear")
async def clear_knowledge_base():
    """Clear all uploaded documents."""
    result = chatbot.clear_knowledge_base()
    return result
```

**When to Use:**
- Reset knowledge base
- Start with new documents
- Clean up old data
- Testing/debugging

**Practical Usage:**

**Using cURL:**
```bash
curl -X POST http://localhost:8000/clear
```

**Using Python:**
```python
response = requests.post("http://localhost:8000/clear")
result = response.json()

print(result)
# Output: {"success": true}
```

**Response:**
```json
{
  "success": true,
  "message": "Knowledge base cleared"
}
```

---

### **Endpoint 6: GET /conversation-history (Chat History)**

**Purpose**: Retrieve conversation history

**Endpoint Details:**
```python
@app.get("/conversation-history")
async def get_conversation_history():
    """Get conversation history."""
    return {
        "history": chatbot.conversation_history,
        "total_queries": len(chatbot.conversation_history)
    }
```

**When to Use:**
- Get chat history
- Analyze queries and responses
- Debug conversation flow
- Track performance metrics

**Practical Usage:**

**Using cURL:**
```bash
curl http://localhost:8000/conversation-history
```

**Response:**
```json
{
  "history": [
    {
      "query": "How many annual leaves?",
      "answer": "Based on the company policy...",
      "timestamp": "2024-11-28T10:35:12.345678",
      "conversation_id": "web_ui",
      "chunks_used": 4,
      "confidence": 0.93
    },
    {
      "query": "What about sick leaves?",
      "answer": "Employees are entitled to 10 sick leaves...",
      "timestamp": "2024-11-28T10:36:45.123456",
      "conversation_id": "web_ui",
      "chunks_used": 3,
      "confidence": 0.91
    }
  ],
  "total_queries": 2
}
```

---

## Data Models (Pydantic)

Pydantic models define the structure of requests and responses. They automatically validate data.

### **QueryRequest**
```python
class QueryRequest(BaseModel):
    query: str                              # Required
    conversation_id: Optional[str] = None   # Optional
    
    # What it does:
    # - Validates query is a string
    # - Checks query is not empty (required)
    # - conversation_id can be None or string
    # - If JSON received doesn't match, returns 422 Unprocessable Entity
```

**Example Valid Requests:**
```python
# Minimal
{"query": "How many leaves?"}

# Full
{
    "query": "How many leaves?",
    "conversation_id": "conv_123"
}
```

**Example Invalid Requests:**
```python
# Missing query
{"conversation_id": "conv_123"}
# Error: 422 - query is required

# query is not string
{"query": 123}
# Error: 422 - query must be string

# Empty query
{"query": ""}
# Error: 422 - query must not be empty
```

### **QueryResponse**
```python
class QueryResponse(BaseModel):
    answer: str                          # The generated answer
    sources: List[Dict[str, Any]]       # Source documents
    confidence: float                   # 0-1 confidence score
    query: str                          # Original query
    chunks_used: int                    # Number of chunks
    metadata: Dict[str, Any]            # Additional info
```

### **UploadResponse**
```python
class UploadResponse(BaseModel):
    success: bool                       # Did upload succeed?
    document_name: str                  # Name of document
    chunks_created: int                 # Number of chunks
    tokens_indexed: int                 # Tokens in KB
    metadata: Dict[str, Any]            # File info
    error: Optional[str] = None         # Error message if failed
```

### **StatusResponse**
```python
class StatusResponse(BaseModel):
    ready: bool                         # KB ready for queries?
    documents_uploaded: int             # Number of documents
    conversation_history_length: int    # Number of queries
    documents: List[Dict[str, Any]]    # List of documents
```

---

## Request/Response Flow

### **Complete Flow: Upload + Query**

```
┌─────────────────────────────────────────────────────────────┐
│ TIMELINE OF COMPLETE CHATBOT INTERACTION                   │
└─────────────────────────────────────────────────────────────┘

TIME 0s: USER OPENS BROWSER
         ↓
         Streamlit UI starts
         Connects to FastAPI backend

TIME 1s: USER UPLOADS DOCUMENT
         ↓
         POST /upload (file: HR_Policy.pdf)
         ↓
         FastAPI receives file
         ↓
         app.py -> chatbot.upload_document()
         ↓
         Component 1: DocumentLoader
           - Reads PDF
           - Extracts text (25,432 chars)
         ↓ (1-2 seconds)
         Component 2: Preprocessing
           - Cleans text (24,156 chars)
         ↓
         Component 3: Chunking
           - Creates 47 chunks
         ↓ (1 second)
         Component 4: Embeddings
           - Loads model (first time only)
           - Creates 47 embeddings (384-dim vectors)
         ↓ (2-3 seconds)
         Component 5: Vector Store
           - Stores in ChromaDB
           - Indexes for search
         ↓
         RESPONSE: 200 OK
         {
           "success": true,
           "chunks_created": 47,
           "tokens_indexed": 7234
         }
         ↓
         UI shows: "✓ Document uploaded successfully"

TIME 10s: USER TYPES QUESTION
          ↓
          "How many annual leaves do I get?"
          ↓
          User clicks "Send"

TIME 11s: QUERY SENT TO BACKEND
          ↓
          POST /query
          {"query": "How many annual leaves..."}
          ↓
          FastAPI receives request
          ↓
          app.py -> chatbot.ask(query)
          ↓
          Component 4: Embeddings
            - Embeds query to vector
          ↓ (200ms)
          Component 6: Retriever
            - Searches vector DB
            - Finds top-5 chunks
            - Scores them (0.945, 0.927, 0.892, etc.)
          ↓ (100-300ms)
          Component 7: Context Builder
            - Formats chunks
            - Counts tokens (~850)
          ↓ (50ms)
          Component 8: Prompt Builder
            - Adds system instructions
            - Adds context
            - Adds question
          ↓ (50ms)
          Component 9: LLM Service
            - Sends prompt to Mistral-7B
            - Generates response (token by token)
          ↓ (10-30 seconds)
          Component 10: Response Handler
            - Formats answer
            - Adds sources
            - Calculates confidence
          ↓
          RESPONSE: 200 OK
          {
            "answer": "Based on the company policy...",
            "sources": [{...}],
            "confidence": 0.93
          }
          ↓
          UI shows answer with sources

TOTAL TIME: ~15-30 seconds (most time in LLM inference)
```

### **Detailed Request Flow: POST /query**

```
REQUEST ARRIVES AT FASTAPI
│
├─ 1. ROUTE MATCHING
│  - FastAPI matches URL /query
│  - Method POST
│  - Function: query_chatbot
│
├─ 2. REQUEST PARSING
│  - FastAPI reads request body
│  - Parses JSON
│  Example JSON:
│  {
│    "query": "How many leaves?",
│    "conversation_id": "conv_123"
│  }
│
├─ 3. PYDANTIC VALIDATION
│  - FastAPI validates against QueryRequest model
│  - Checks:
│    ✓ query exists
│    ✓ query is string
│    ✓ query is not empty
│    ✓ conversation_id is string (if provided)
│
├─ 4. TYPE CONVERSION
│  - Converts JSON strings to Python objects
│  - Creates QueryRequest instance:
│    QueryRequest(
│      query="How many leaves?",
│      conversation_id="conv_123"
│    )
│
├─ 5. ENDPOINT FUNCTION CALLED
│  - async def query_chatbot(request: QueryRequest):
│
├─ 6. BUSINESS LOGIC EXECUTION
│  - Checks if KB is ready
│  - Calls chatbot.ask(query)
│  - Executes all 10 components
│  - Gets response
│
├─ 7. RESPONSE BUILDING
│  - Formats response as QueryResponse model
│  - Validates response structure
│  - Converts to JSON
│
├─ 8. HTTP RESPONSE SENT
│  - Status: 200 OK
│  - Content-Type: application/json
│  - Body: JSON response
│
└─ END: CLIENT RECEIVES RESPONSE
```

---

## Error Handling

### **How Errors Work in FastAPI**

**Without Error Handling:**
```python
# This would crash if KB is not ready
@app.post("/query")
async def query_chatbot(request: QueryRequest):
    response = chatbot.ask(request.query)  # Crashes if chatbot is None
    return response
```

**With Error Handling:**
```python
@app.post("/query")
async def query_chatbot(request: QueryRequest):
    # Check if chatbot exists
    if not chatbot:
        raise HTTPException(
            status_code=500,
            detail="Chatbot not initialized"
        )
    
    # Check if KB is ready
    if not chatbot.knowledge_base_ready:
        raise HTTPException(
            status_code=400,
            detail="No documents uploaded. Please upload HR policy documents first."
        )
    
    try:
        # Try to process
        response = chatbot.ask(query=request.query)
        return QueryResponse(**response)
    
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    
    except Exception as e:
        # Catch unexpected errors
        logger.error(f"Error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
```

### **HTTP Status Codes**

| Code | Meaning | Example |
|------|---------|---------|
| 200 | Success | Query answered successfully |
| 400 | Bad Request | Missing document, invalid input |
| 404 | Not Found | Endpoint doesn't exist |
| 422 | Validation Error | Query not a string |
| 500 | Server Error | Unexpected error in processing |

### **Error Response Examples**

**400: Knowledge Base Not Ready**
```bash
$ curl -X POST -H "Content-Type: application/json" \
  -d '{"query": "How many leaves?"}' \
  http://localhost:8000/query

HTTP/1.1 400 Bad Request
Content-Type: application/json

{
  "detail": "No documents uploaded. Please upload HR policy documents first."
}
```

**422: Invalid Input**
```bash
$ curl -X POST -H "Content-Type: application/json" \
  -d '{"query": 123}' \
  http://localhost:8000/query

HTTP/1.1 422 Unprocessable Entity
Content-Type: application/json

{
  "detail": [
    {
      "loc": ["body", "query"],
      "msg": "str type expected",
      "type": "type_error.str"
    }
  ]
}
```

**500: Server Error**
```bash
HTTP/1.1 500 Internal Server Error

{
  "detail": "LLM inference failed: timeout"
}
```

---

## Practical Usage Examples

### **Example 1: Upload Document via Python**

```python
import requests

# 1. Upload a document
print("Uploading document...")
with open("HR_Policy.pdf", "rb") as f:
    files = {"file": f}
    response = requests.post(
        "http://localhost:8000/upload",
        files=files
    )

result = response.json()

if result["success"]:
    print(f"✓ Uploaded: {result['document_name']}")
    print(f"  Chunks: {result['chunks_created']}")
    print(f"  Tokens: {result['tokens_indexed']}")
else:
    print(f"✗ Error: {result.get('error')}")

# 2. Check status
print("\nChecking status...")
response = requests.get("http://localhost:8000/status")
status = response.json()

print(f"Ready: {status['ready']}")
print(f"Documents: {status['documents_uploaded']}")
print(f"Queries: {status['conversation_history_length']}")
```

### **Example 2: Ask Questions via Python**

```python
import requests
import time

questions = [
    "How many annual leaves do I get?",
    "What about sick leaves?",
    "Can I work from home?",
    "What is the cryptocurrency policy?"
]

for question in questions:
    print(f"\nQ: {question}")
    
    # Send query
    response = requests.post(
        "http://localhost:8000/query",
        json={"query": question},
        timeout=60
    )
    
    if response.status_code == 200:
        data = response.json()
        
        print(f"A: {data['answer'][:100]}...")
        print(f"Confidence: {data['confidence']:.0%}")
        print(f"Sources: {data['chunks_used']} chunks")
        
        for i, source in enumerate(data['sources'], 1):
            print(f"  {i}. {source['document']} ({int(source['relevance']*100)}%)")
    else:
        print(f"Error: {response.status_code}")
        print(f"Details: {response.json()}")
```

### **Example 3: Automated Testing Pipeline**

```python
import requests
import json

def test_chatbot_api():
    base_url = "http://localhost:8000"
    
    # Test 1: Health check
    print("Test 1: Health Check")
    response = requests.get(f"{base_url}/")
    assert response.status_code == 200
    print("✓ API is running")
    
    # Test 2: Check status (should be empty)
    print("\nTest 2: Initial Status")
    response = requests.get(f"{base_url}/status")
    status = response.json()
    assert status["documents_uploaded"] == 0
    print("✓ KB is empty")
    
    # Test 3: Upload document
    print("\nTest 3: Upload Document")
    with open("SAMPLE_HR_POLICY_2024.txt", "rb") as f:
        files = {"file": f}
        response = requests.post(f"{base_url}/upload", files=files)
    assert response.status_code == 200
    upload_result = response.json()
    assert upload_result["success"] == True
    print(f"✓ Uploaded: {upload_result['chunks_created']} chunks")
    
    # Test 4: Query with good answer
    print("\nTest 4: Good Query")
    response = requests.post(
        f"{base_url}/query",
        json={"query": "How many annual leaves?"}
    )
    assert response.status_code == 200
    answer = response.json()
    assert answer["confidence"] > 0.7
    assert len(answer["sources"]) > 0
    print(f"✓ Got answer with {answer['chunks_used']} sources")
    
    # Test 5: Query with missing info
    print("\nTest 5: Missing Information Query")
    response = requests.post(
        f"{base_url}/query",
        json={"query": "Cryptocurrency policy?"}
    )
    assert response.status_code == 200
    answer = response.json()
    assert "cannot find" in answer["answer"].lower()
    print("✓ Correctly identified missing info (no hallucination)")
    
    # Test 6: Check history
    print("\nTest 6: Conversation History")
    response = requests.get(f"{base_url}/conversation-history")
    history = response.json()
    assert history["total_queries"] == 2
    print(f"✓ {history['total_queries']} queries in history")
    
    # Test 7: Clear KB
    print("\nTest 7: Clear Knowledge Base")
    response = requests.post(f"{base_url}/clear")
    assert response.status_code == 200
    print("✓ KB cleared")
    
    # Test 8: Verify KB is empty
    print("\nTest 8: Verify Empty")
    response = requests.get(f"{base_url}/status")
    status = response.json()
    assert status["documents_uploaded"] == 0
    print("✓ Confirmed: KB is empty")
    
    print("\n" + "="*50)
    print("ALL TESTS PASSED! ✓")
    print("="*50)

if __name__ == "__main__":
    test_chatbot_api()
```

### **Example 4: Interactive CLI Tool**

```python
import requests

def chatbot_cli():
    base_url = "http://localhost:8000"
    
    print("╔════════════════════════════════════╗")
    print("║  HR Knowledge Chatbot - CLI Tool   ║")
    print("╚════════════════════════════════════╝\n")
    
    while True:
        print("\nOptions:")
        print("1. Upload document")
        print("2. Ask a question")
        print("3. Check status")
        print("4. View history")
        print("5. Clear KB")
        print("6. Exit")
        
        choice = input("\nSelect (1-6): ").strip()
        
        if choice == "1":
            filepath = input("Enter file path: ")
            with open(filepath, "rb") as f:
                response = requests.post(
                    f"{base_url}/upload",
                    files={"file": f}
                )
            result = response.json()
            if result["success"]:
                print(f"✓ Uploaded {result['document_name']}")
            else:
                print(f"✗ Error: {result.get('error')}")
        
        elif choice == "2":
            query = input("Enter question: ")
            response = requests.post(
                f"{base_url}/query",
                json={"query": query},
                timeout=60
            )
            if response.status_code == 200:
                data = response.json()
                print(f"\n{data['answer']}\n")
                print(f"Confidence: {data['confidence']:.0%}")
                print(f"Sources used: {data['chunks_used']}")
            else:
                print(f"Error: {response.json()}")
        
        elif choice == "3":
            response = requests.get(f"{base_url}/status")
            status = response.json()
            print(f"\nReady: {status['ready']}")
            print(f"Documents: {status['documents_uploaded']}")
            print(f"Queries: {status['conversation_history_length']}")
        
        elif choice == "4":
            response = requests.get(f"{base_url}/conversation-history")
            history = response.json()
            for i, h in enumerate(history["history"], 1):
                print(f"\n{i}. Q: {h['query'][:50]}...")
                print(f"   Confidence: {h['confidence']:.0%}")
        
        elif choice == "5":
            if input("Clear KB? (yes/no): ").lower() == "yes":
                requests.post(f"{base_url}/clear")
                print("✓ Cleared")
        
        elif choice == "6":
            print("Goodbye!")
            break

if __name__ == "__main__":
    chatbot_cli()
```

---

## Running & Testing

### **Start Backend**

```bash
cd hr_knowledge_chatbot

# Activate venv
source venv/bin/activate

# Start FastAPI
uvicorn app:app --reload --port 8000
```

**Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
INFO:     HRKnowledgeChatbot initialized with all components
```

### **Test with cURL**

```bash
# 1. Health check
curl http://localhost:8000/

# 2. Upload
curl -X POST -F "file=@HR_Policy.pdf" http://localhost:8000/upload

# 3. Query
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "How many leaves?"}' \
  http://localhost:8000/query

# 4. Status
curl http://localhost:8000/status
```

### **Auto-Generated API Docs**

FastAPI automatically generates interactive documentation:

**Swagger UI:**
```
http://localhost:8000/docs
```

**ReDoc:**
```
http://localhost:8000/redoc
```

Visit these URLs in your browser to test endpoints interactively!

### **Enable Debug Logging**

Add to `app.py`:
```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

@app.post("/query")
async def query_chatbot(request: QueryRequest):
    logger.debug(f"Query received: {request.query}")
    logger.debug(f"KB ready: {chatbot.knowledge_base_ready}")
    
    response = chatbot.ask(request.query)
    
    logger.debug(f"Response chunks: {response['chunks_used']}")
    logger.debug(f"Response confidence: {response['confidence']}")
    
    return QueryResponse(**response)
```

---

## Advanced Topics

### **Async/Concurrent Requests**

FastAPI handles concurrent requests automatically:

```python
# Multiple requests can be processed simultaneously
async def query_chatbot(request: QueryRequest):
    # This is async, so other requests don't block
    response = await chatbot.ask(request.query)  # If chatbot.ask supported async
    return response
```

### **Adding New Endpoints**

To add a new endpoint:

```python
@app.get("/custom-endpoint")
async def custom_endpoint():
    """Description of what this does."""
    result = do_something()
    return {"result": result}

# Or with parameters
@app.post("/custom-with-data")
async def custom_with_data(request: MyModel):
    """Process custom data."""
    return {"processed": True}
```

### **Middleware for Logging**

```python
from fastapi.middleware import Middleware
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
import time

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start = time.time()
        response = await call_next(request)
        duration = time.time() - start
        print(f"{request.method} {request.url.path} - {response.status_code} ({duration:.2f}s)")
        return response

app.add_middleware(LoggingMiddleware)
```

---

## Summary

### **The 6 Endpoints**

| Endpoint | Method | Purpose | Main Flow |
|---|---|---|---|
| `/` | GET | Health check | Direct response |
| `/upload` | POST | Upload docs | File → All components → Index |
| `/query` | POST | Ask question | Query → Components 4-10 → Answer |
| `/status` | GET | KB status | Return KB state |
| `/clear` | POST | Reset KB | Delete all data |
| `/conversation-history` | GET | Chat history | Return queries & responses |

### **Key Concepts**

✅ **FastAPI** - Modern web framework
✅ **Pydantic** - Request/Response validation
✅ **HTTPException** - Error handling
✅ **Async** - Non-blocking requests
✅ **Auto docs** - Self-documenting API

### **Practical Usage Pattern**

```
1. Start FastAPI: uvicorn app:app --reload
2. Send requests: curl, Python, Streamlit, etc.
3. FastAPI routes to endpoint
4. Endpoint calls business logic (components 1-10)
5. Response sent back to client
```

You now understand the complete FastAPI backend! 🚀
