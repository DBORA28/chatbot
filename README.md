# 🤖 HR Knowledge Chatbot - RAG-Based AI Assistant

A production-grade **Retrieval Augmented Generation (RAG)** chatbot that answers HR policy questions with:
- ✅ **Hallucination Detection** - Finds false claims automatically
- ✅ **Grounding Scores** - Measures answer quality (0-1 scale)
- ✅ **Evaluation Framework** - 5 built-in test cases
- ✅ **Local-First** - Runs entirely on your computer

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/downloads/)
[![Status: Production Ready](https://img.shields.io/badge/Status-Production%20Ready-green)]()
[![Beginner Friendly](https://img.shields.io/badge/Beginner-Friendly-brightgreen)]()

> **New to programming?** Start with [BEGINNER_SETUP_GUIDE.md](BEGINNER_SETUP_GUIDE.md) - step-by-step instructions for everyone!

## 🎯 What This Project Teaches

This is an **educational implementation** that demonstrates:

- **Complete RAG Pipeline** (10 integrated components)
- **Document Processing** (upload, extract, preprocess, chunk)
- **Vector Embeddings** (semantic understanding)
- **Semantic Search** (retrieval from vector database)
- **LLM Integration** (local inference)
- **Prompt Engineering** (grounded generation)
- **Backend Architecture** (FastAPI REST API)
- **Frontend Development** (Streamlit UI)
- **Conversation Management** (stateful chat)

## 🏗️ Architecture Overview

### 10 Components (Layered Pipeline)

```
┌─────────────────────────────────────────────────────────┐
│ DOCUMENT UPLOAD PHASE (Training)                        │
├─────────────────────────────────────────────────────────┤
│ 1. Document Loader    → Load files (PDF, DOCX, TXT)    │
│ 2. Preprocessing      → Clean & normalize text          │
│ 3. Chunking          → Split into overlapping pieces    │
│ 4. Embeddings        → Convert text to vectors (384-D)  │
│ 5. Vector Store      → Index in ChromaDB                │
└─────────────────────────────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────┐
│ QUERY PHASE (Inference)                                 │
├─────────────────────────────────────────────────────────┤
│ 6. Retriever         → Semantic search (top-K)         │
│ 7. Context Builder   → Assemble retrieved chunks       │
│ 8. Prompt Builder    → Create LLM prompt               │
│ 9. LLM Service       → Mistral-7B inference            │
│10. Chatbot (Main)    → Orchestrate all components      │
└─────────────────────────────────────────────────────────┘
```

## ⚡ Quick Start - 3 Steps

### Prerequisites
- Python 3.10+
- pip package manager
- Ollama (optional, for LLM generation)

### 1️⃣ Setup Environment

```bash
cd /Users/ayush.rai/Documents/ai-labs-base/hr_knowledge_chatbot
source backend/venv/bin/activate
pip install fastapi uvicorn streamlit sentence-transformers chromadb requests pdfplumber python-docx
```

### 2️⃣ Run Evaluation (Demo Mode - 30 seconds)

```bash
python run_evaluation.py --mode demo
```

**Output:**
- ✅ 5 test cases executed
- ✅ Hallucination detection results
- ✅ Grounding quality scores  
- ✅ JSON report: `evaluation_report.json`

### 3️⃣ Run Full Chatbot

```bash
# Terminal 1: Start Ollama (optional)
ollama serve

# Terminal 2: Start FastAPI backend
uvicorn app:app --reload --port 8000

# Terminal 3: Start Streamlit UI (optional)
streamlit run streamlit_app.py
```

**Access Points:**
- FastAPI Docs: `http://localhost:8000/docs`
- Streamlit UI: `http://localhost:8501`

## ✨ New: Evaluation & Hallucination Detection Framework

### What's New (2024-11-30)

Built-in production-grade evaluation system:
- **Hallucination Detector** - Identifies false claims with severity levels
- **Grounding Evaluator** - Measures answer quality (0-1 scale)
- **Test Suite Manager** - 5 built-in test cases + custom support
- **Automated Reports** - JSON + terminal output with recommendations
- **Fix Suggestions** - Automatic improvement recommendations

### Quick Evaluation

```bash
# Run evaluation (30 seconds)
python run_evaluation.py --mode demo

# View results
cat evaluation_report.json | python -m json.tool
```

### Expected Results (Production-Ready)
```
✅ Pass Rate: 100%
✅ Hallucination Rate: 0%
✅ Grounding Score: 0.90
✅ Citation Density: 0.80
```

### Key Features
- 🔴 Hallucination severity: Low / Medium / High
- 📊 Grounding score: Retrieval (40%) + Citations (40%) + Variety (20%)
- 🧪 5 test cases covering edge cases
- 📝 Automatic fix recommendations

For detailed guide: See [EVALUATION_GUIDE.md](EVALUATION_GUIDE.md)

---

## 📋 Project Structure

```
hr_knowledge_chatbot/
│
├── backend/                       # Core RAG Pipeline (10 components)
│   ├── __init__.py                # Package initialization
│   ├── document_loader.py         # Component 1: File loading & extraction
│   ├── preprocessing.py           # Components 2-3: Preprocessing & chunking
│   ├── embeddings.py              # Components 4-5: Embeddings & vector store
│   ├── retriever.py               # Components 6-7: Retriever & context builder
│   ├── prompt_builder.py          # Components 8-9: Prompt builder & LLM
│   ├── chatbot.py                 # Component 10: Main orchestrator
│   └── venv/                      # Python virtual environment
│
├── Evaluation Framework (NEW!) ⭐
│   ├── eval_framework.py          # Hallucination detection + evaluation
│   ├── run_evaluation.py          # Complete evaluation runner
│
├── API & UI
│   ├── app.py                     # FastAPI backend server
│   └── streamlit_app.py           # Streamlit frontend UI
│
├── Documentation ⭐
│   ├── README.md                  # This file
│   ├── QUICKSTART.md              # 1-minute setup guide
│   ├── EVALUATION_GUIDE.md        # Complete evaluation reference
│   ├── IMPLEMENTATION_SUMMARY.md  # Implementation overview
│   ├── ARCHITECTURE.md            # System architecture
│   └── API_EXAMPLES.md            # API endpoint examples
│
├── Storage (auto-created)
│   ├── knowledge_base/            # ChromaDB vector store
│   ├── uploaded_documents/        # Temporary file storage
│   └── evaluation_report.json     # Evaluation results
│
└── requirements.txt               # Python dependencies
```

## 🔄 Data Flow: Complete Workflow

### Workflow A: Document Upload

```
User uploads HR_Policy.pdf
         │
         ▼
1. DocumentLoader
   - Validate file (PDF, DOCX, TXT)
   - Extract text with pdfplumber
   - Track page numbers & metadata
   
   Output: Raw text + pages
         │
         ▼
2. TextPreprocessor
   - Remove extra whitespace
   - Remove PDF artifacts
   - Normalize newlines
   
   Output: Cleaned text
         │
         ▼
3. ChunkingEngine
   - Split into 400-word chunks
   - Add 15% overlap (60 words)
   - Break at sentence boundaries
   
   Output: 50 chunks with overlap
         │
         ▼
4. EmbeddingModel
   - Use all-MiniLM-L6-v2
   - Create 384-dimensional vectors
   - One vector per chunk
   
   Output: 50 embeddings (vectors)
         │
         ▼
5. VectorStore (ChromaDB)
   - Store chunks with embeddings
   - Index for fast search
   - Save metadata (doc name, page, section)
   
   Output: Searchable knowledge base
```

### Workflow B: User Query

```
User asks: "How many annual leaves?"
         │
         ▼
6. Retriever
   - Embed question (same model as chunks)
   - Search vector DB
   - Calculate cosine similarity
   - Return top-5 chunks with scores
   
   Output: [
     {id: "chunk_12", text: "...", similarity: 0.92},
     {id: "chunk_15", text: "...", similarity: 0.78},
     ...
   ]
         │
         ▼
7. ContextBuilder
   - Format chunks with source markers
   - Count tokens (~234 tokens)
   - Truncate if > 1000 tokens
   - Maintain metadata
   
   Output: Formatted context string
         │
         ▼
8. PromptBuilder
   - Add system instructions
   - Include context
   - Add user question
   - Create final prompt
   
   Output: Complete prompt for LLM
         │
         ▼
9. LLMService
   - Send to Mistral-7B via Ollama
   - Generate response (token by token)
   - Return complete answer
   
   Output: Generated text answer
         │
         ▼
10. ChatBot (Orchestrator)
    - Format response
    - Track sources
    - Calculate confidence
    - Store in conversation history
    
    Output: Answer + sources + metadata
         │
         ▼
Streamlit UI displays answer with sources
```

## 🔑 Key Concepts

### 1. Embeddings
- Text → 384 numbers (vector)
- Captures semantic meaning
- Similar texts have similar vectors
- Example: "annual leaves" and "yearly leave allowance" have high similarity

### 2. Semantic Search
- Find relevant documents by meaning, not keywords
- Uses cosine similarity between vectors
- Fast with indexed vector database
- Returns scored results (0-1 confidence)

### 3. RAG (Retrieval-Augmented Generation)
- Retrieve relevant facts first
- Ground LLM response in those facts
- Prevents hallucination
- Provides source attribution

### 4. Chunking & Overlap
- Split documents into ~400-word pieces
- 15% overlap between chunks
- Prevents important context from falling between chunks
- Enables precise retrieval

### 5. Token Management
- LLMs have context windows (8K tokens for Mistral)
- Must fit: system prompt + context + question + response
- Roughly: 500 + 1000 + 100 + 500 = 2100 tokens (safe)

## 📊 Component Details

### Component 1: Document Loader
**File:** `backend/document_loader.py`

Handles:
- File validation (type, size)
- Text extraction (PDF, DOCX, TXT)
- Metadata tracking
- Error handling

```python
loader = DocumentLoader()
result = loader.load_file("HR_Policy.pdf")
# Returns: {success, text, pages, metadata}
```

### Component 2: Text Preprocessing
**File:** `backend/preprocessing.py`

Cleans:
- Extra whitespace
- PDF artifacts (page numbers, headers)
- Special characters
- Inconsistent formatting

```python
preprocessor = TextPreprocessor()
cleaned = preprocessor.preprocess(raw_text)
```

### Component 3: Chunking
**File:** `backend/preprocessing.py`

Splits text with:
- Configurable chunk size (default: 400 words)
- Overlap percentage (default: 15%)
- Sentence-aware boundaries

```python
chunker = ChunkingEngine(chunk_size=400, overlap_pct=0.15)
chunks = chunker.chunk(cleaned_text, metadata={...})
# Returns: [{text, chunk_id, word_count, metadata}, ...]
```

### Component 4: Embeddings
**File:** `backend/embeddings.py`

Creates vectors using:
- Model: `all-MiniLM-L6-v2`
- Dimensions: 384
- Uses: Sentence-Transformers library

```python
model = EmbeddingModel()
embedding = model.embed_text("text here")  # 384-dim vector
```

### Component 5: Vector Store
**File:** `backend/embeddings.py`

Stores in:
- ChromaDB (local, persistent)
- Collections with metadata
- Indexed for fast search

```python
store = VectorStore()
store.add_documents(chunks, embeddings_model)
results = store.search(query_embedding, k=5)
```

### Component 6: Retriever
**File:** `backend/retriever.py`

Retrieves:
- Top-K most similar chunks
- With similarity scores
- Filtered by threshold (0.5+)

```python
retriever = Retriever(vector_store, embeddings_model, k=5)
results = retriever.retrieve("How many leaves?")
# Returns: {chunks, confidence, best_match_score, ...}
```

### Component 7: Context Builder
**File:** `backend/retriever.py`

Builds:
- Formatted context from chunks
- Token counting
- Source attribution
- Truncation if needed

```python
builder = ContextBuilder(max_tokens=1000)
context = builder.build(retrieval_result)
# Returns: {context, chunks_used, token_estimate, source_references}
```

### Component 8: Prompt Builder
**File:** `backend/prompt_builder.py`

Creates:
- System instructions
- Document context section
- User question section
- Clear structure for LLM

```python
builder = PromptBuilder()
prompt_data = builder.build(context, query)
# Returns: {full_prompt, system_prompt, context_section, ...}
```

### Component 9: LLM Service
**File:** `backend/prompt_builder.py`

Runs:
- Mistral-7B via Ollama
- Sends complete prompt
- Generates response
- Handles timeouts & errors

```python
llm = LLMService(model_name="mistral")
result = llm.generate(prompt, temperature=0.3)
# Returns: {response, tokens_generated, stop_reason, ...}
```

### Component 10: Chatbot (Orchestrator)
**File:** `backend/chatbot.py`

Orchestrates:
- Document upload pipeline
- Query processing pipeline
- Conversation management
- State tracking

```python
chatbot = HRKnowledgeChatbot(
    document_loader, preprocessor, chunking_engine,
    embeddings_model, vector_store, retriever,
    context_builder, prompt_builder, llm_service
)

# Upload phase
result = chatbot.upload_document("HR_Policy.pdf")

# Query phase
response = chatbot.ask("How many leaves?")
```

## 🧪 Testing

### Test Component 1: Document Loading
```bash
cd backend
python document_loader.py
```

Shows:
- Sample HR policy creation
- Text extraction
- Metadata tracking

### Test Components 2-3: Preprocessing & Chunking
```bash
python preprocessing.py
```

Shows:
- Raw text
- After preprocessing
- Chunks with overlap

### Test Components 4-5: Embeddings & Vector Store
```bash
python embeddings.py
```

Shows:
- Embedding vectors
- Similarity scores
- Vector DB search

## 📡 API Endpoints (FastAPI)

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/` | API info |
| POST | `/upload` | Upload document |
| POST | `/query` | Ask question |
| GET | `/status` | Knowledge base status |
| POST | `/clear` | Clear knowledge base |
| GET | `/conversation-history` | Get chat history |

### Example Usage

```bash
# Upload a document
curl -X POST \
  -F "file=@HR_Policy.pdf" \
  http://localhost:8000/upload

# Ask a question
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "How many annual leaves?"}' \
  http://localhost:8000/query

# Get status
curl http://localhost:8000/status
```

## 🎨 Frontend Features

Streamlit UI includes:

1. **Chat Tab**
   - Conversation display
   - Real-time message input
   - Source attribution
   - Confidence scores

2. **Document Management Tab**
   - File upload
   - KB status
   - Document list
   - Clear KB option

3. **About Tab**
   - Architecture explanation
   - Troubleshooting guide
   - Component overview

## ⚙️ Configuration

### Chunking Parameters
```python
ChunkingEngine(
    chunk_size=400,       # Words per chunk
    overlap_pct=0.15,     # 15% overlap
    break_on_sentences=True  # Sentence-aware boundaries
)
```

### Retrieval Parameters
```python
Retriever(
    vector_store=vs,
    embeddings_model=em,
    k=5,                  # Retrieve top-5
    similarity_threshold=0.5  # Min 0.5 similarity
)
```

### Context Parameters
```python
ContextBuilder(
    max_tokens=1000       # Max tokens in context
)
```

### LLM Parameters
```python
llm.generate(
    prompt=prompt,
    temperature=0.3,      # Deterministic (0=no randomness)
    max_tokens=500,       # Max response length
    top_p=0.9             # Nucleus sampling
)
```

## 🐛 Troubleshooting

### "Backend API not available"
- Ensure FastAPI is running: `uvicorn app:app --reload --port 8000`
- Check port 8000 is not in use
- Check logs for errors

### "No documents in knowledge base"
- Upload documents via UI or API
- Check `knowledge_base/` directory for persistent storage
- Run status endpoint to verify

### "LLM not generating answers"
- Ensure Ollama is running: `ollama serve`
- Verify Mistral model: `ollama pull mistral`
- Check Ollama logs for errors
- System falls back to extraction mode if LLM unavailable

### "Slow retrieval"
- Embedding (< 1 sec) and retrieval (< 1 sec) should be fast
- If slow, check:
  - Number of documents in KB
  - System resources (CPU, RAM)
  - Embedding model (try smaller model)

### "Poor answer quality"
- Upload more comprehensive HR documents
- Adjust chunking parameters (smaller chunks = more precise)
- Increase k (retrieve more chunks)
- Lower similarity threshold to allow more results

## 🔗 Connection to ai-labs-base

This chatbot implements concepts from the enterprise ai-labs-base:

| Component | ai-labs-base |
|-----------|---|
| Document processing | Embedzilla |
| Embeddings | Embedzilla service |
| Vector storage | Knowledge Base service |
| Retrieval | MCP Server tools |
| Context assembly | Context Manager |
| Prompt building | Prompt engineering |
| LLM inference | Inference Service / vLLM |
| Orchestration | Ghost Operators |

## 📚 Learning Outcomes

After working through this project, you understand:

✓ Complete RAG pipeline (10 integrated components)
✓ Document processing and chunking strategies
✓ Embedding models and vector search
✓ Semantic similarity and relevance scoring
✓ Retrieval-augmented generation
✓ Prompt engineering for LLMs
✓ Local LLM deployment and inference
✓ FastAPI backend design
✓ Streamlit frontend development
✓ Conversation state management
✓ Error handling and fallbacks
✓ Performance optimization
✓ Vector database concepts
✓ Hallucination prevention

## 🚀 Next Steps

1. **Experiment with parameters:**
   - Change chunk size/overlap
   - Adjust k (number of retrieved chunks)
   - Try different temperature values

2. **Add features:**
   - Conversation memory (longer context)
   - Multiple KB collections
   - Admin dashboard
   - Evaluation metrics

3. **Performance optimization:**
   - Add caching for frequent queries
   - Batch processing for uploads
   - Async LLM calls

4. **Production deployment:**
   - Docker containerization
   - Database for persistence
   - Authentication & authorization
   - Rate limiting
   - Monitoring & logging

## 📄 License

MIT License - Use for educational and commercial purposes

## 🙋 Questions?

Refer to:
- Theory document: `RAG_CHATBOT_THEORY.md`
- Architecture guide: `ARCHITECTURE.md`
- Component code comments for detailed explanations
