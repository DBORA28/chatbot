# HR Knowledge Chatbot - Architecture & Implementation Guide

## Project Structure
```
hr_knowledge_chatbot/
├── backend/
│   ├── __init__.py
│   ├── document_loader.py      # Component 1: Load & extract text from files
│   ├── preprocessing.py        # Component 2: Clean and normalize text
│   ├── chunking.py             # Component 3: Split into overlapping chunks
│   ├── embeddings.py           # Component 4: Convert text to vectors
│   ├── vector_store.py         # Component 5: Store in ChromaDB
│   ├── retriever.py            # Component 6: Semantic search
│   ├── context_builder.py      # Component 7: Combine retrieved chunks
│   ├── prompt_builder.py       # Component 8: Build LLM prompt
│   ├── llm_service.py          # Component 9: Local LLM inference
│   ├── chatbot.py              # Component 10: Orchestrate everything
│   └── config.py               # Configuration
├── app.py                      # FastAPI app
├── streamlit_app.py            # Streamlit frontend
├── knowledge_base/             # Stored vector embeddings
├── uploaded_documents/         # Temporary file storage
├── tests/                      # Test files
├── requirements.txt            # Dependencies
└── README.md
```

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────┐
│          DOCUMENT UPLOAD PHASE                          │
└─────────────────────────────────────────────────────────┘
                            │
                 ┌──────────┴──────────┐
                 ▼                     ▼
        ┌──────────────────┐  ┌──────────────────┐
        │ 1. Document Loader│  │ 2. Preprocessing │
        │  - Accept PDF     │  │  - Clean text    │
        │  - Extract text   │  │  - Normalize     │
        │  - Identify type  │  │  - Remove noise  │
        └──────────────────┘  └──────────────────┘
                 │                     │
                 └──────────┬──────────┘
                            ▼
                 ┌──────────────────┐
                 │ 3. Chunking      │
                 │  - Split text    │
                 │  - Add overlap   │
                 │  - Preserve ctx  │
                 └──────────────────┘
                            │
                 ┌──────────┴──────────┐
                 ▼                     ▼
        ┌──────────────────┐  ┌──────────────────┐
        │ 4. Embeddings    │  │ 5. Vector Store  │
        │  - Load model    │  │  - Store in DB   │
        │  - Create vectors│  │  - Index chunks  │
        │  - 384-dim       │  │  - Save metadata │
        └──────────────────┘  └──────────────────┘
                 │                     │
                 └────────────┬────────┘
                              ▼
                   ┌──────────────────────┐
                   │  Knowledge Base      │
                   │  (ChromaDB + FAISS)  │
                   └──────────────────────┘

┌─────────────────────────────────────────────────────────┐
│          QUERY/CHAT PHASE                               │
└─────────────────────────────────────────────────────────┘
                            │
                 ┌──────────┴──────────────┐
                 ▼                        ▼
        ┌──────────────────┐    ┌──────────────────┐
        │ User Question    │    │ 4. Embeddings    │
        │ (Chat Interface) │    │  - Embed query   │
        │                  │    │  - Same model    │
        └──────────────────┘    └──────────────────┘
                                        │
                                        ▼
                              ┌──────────────────┐
                              │ 6. Retriever     │
                              │  - Semantic      │
                              │    search        │
                              │  - Top-K chunks  │
                              │  - Similarity    │
                              │    scores        │
                              └──────────────────┘
                                        │
                 ┌──────────┬────────────┴──────────┐
                 ▼          ▼                       ▼
        ┌────────────────────────────────────────────────┐
        │ 7. Context Builder                             │
        │  - Combine top chunks                          │
        │  - Format with sources                         │
        │  - Calculate tokens                            │
        └────────────────────────────────────────────────┘
                            │
                            ▼
                 ┌──────────────────┐
                 │ 8. Prompt Builder│
                 │  - System instr. │
                 │  - Add context   │
                 │  - Add question  │
                 │  - Final prompt  │
                 └──────────────────┘
                            │
                            ▼
                 ┌──────────────────┐
                 │ 9. Local LLM     │
                 │  - Mistral-7B    │
                 │  - Inference     │
                 │  - Generate ans. │
                 └──────────────────┘
                            │
                            ▼
                 ┌──────────────────┐
                 │ 10. Response     │
                 │  - Format answer │
                 │  - Add sources   │
                 │  - Return to UI  │
                 └──────────────────┘
```

## Theory Connection Map

Each component directly implements concepts from the theory document:

| Component | Theory Concept | Key Function |
|-----------|---|---|
| 1. Document Loader | Document Ingestion | Accept and validate uploaded files |
| 2. Preprocessing | Text Preprocessing | Clean extracted text |
| 3. Chunking | Chunking & Overlap | Split into semantic chunks with overlap |
| 4. Embeddings | Embeddings | Convert chunks to vectors using SBERT |
| 5. Vector Store | Vector Database | Store embeddings in ChromaDB |
| 6. Retriever | Retrieval & Semantic Search | Find relevant chunks via cosine similarity |
| 7. Context Builder | Context Assembly | Combine chunks with token counting |
| 8. Prompt Builder | Prompt Engineering | Structure final prompt for LLM |
| 9. LLM Service | LLM Inference | Run Mistral-7B locally |
| 10. Chatbot | RAG Pipeline | Orchestrate complete flow |

## Implementation Strategy

### Phase 1: Core Pipeline (Components 1-5)
- Document loading and preprocessing
- Chunking with overlap
- Embedding generation
- Vector database storage
- Testable with sample documents

### Phase 2: Retrieval & Grounding (Components 6-8)
- Semantic search
- Context building
- Prompt engineering
- Testable with mock queries

### Phase 3: LLM Integration (Component 9)
- Local LLM setup (Mistral-7B via Ollama)
- Inference and response generation
- Grounded answer validation

### Phase 4: Full Pipeline (Component 10)
- Orchestration
- Conversation management
- FastAPI endpoints
- Error handling

### Phase 5: User Interface
- Streamlit frontend
- Document upload
- Chat interface
- Source attribution

## Running the Chatbot

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Download and run Mistral-7B (in separate terminal)
ollama pull mistral
ollama serve

# 3. Run FastAPI backend
uvicorn app:app --reload --port 8000

# 4. Run Streamlit frontend (in separate terminal)
streamlit run streamlit_app.py
```

## Knowledge Base Storage

ChromaDB stores everything needed:
```json
{
  "id": "doc_1_chunk_5",
  "text": "Full chunk text here...",
  "embedding": [0.123, -0.456, ...],  // 384-dimensional vector
  "metadata": {
    "document": "HR_Policy_2024.pdf",
    "page": 3,
    "chunk_index": 5,
    "section": "Annual Leave",
    "timestamp": "2024-11-28"
  }
}
```
