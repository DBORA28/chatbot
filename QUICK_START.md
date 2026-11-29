# ⚡ Quick Start - HR Knowledge Chatbot

**Get the RAG chatbot running in 5 minutes!**

## 📋 Prerequisites

- Python 3.9+
- 8GB RAM
- Ollama installed ([download](https://ollama.ai/))

## 🚀 Setup (One-Time)

```bash
# 1. Navigate to project
cd hr_knowledge_chatbot

# 2. Create & activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download LLM model
ollama pull mistral
```

**Setup time: ~10 minutes (first run, downloading model)**

---

## ▶️ Running the Chatbot (3 Terminals)

### Terminal 1: LLM Server
```bash
ollama serve
# Shows: listening on 127.0.0.1:11434
```

### Terminal 2: Backend API
```bash
cd hr_knowledge_chatbot
source venv/bin/activate
uvicorn app:app --reload --port 8000
# Shows: Uvicorn running on http://0.0.0.0:8000
```

### Terminal 3: Frontend UI
```bash
cd hr_knowledge_chatbot
source venv/bin/activate
streamlit run streamlit_app.py
# Shows: http://localhost:8501
```

**All running? Open** → `http://localhost:8501`

---

## 📚 Use the Chatbot

1. **Go to "Document Management" tab**
2. **Upload**: `knowledge_base/SAMPLE_HR_POLICY_2024.txt`
3. **Click "Chat" tab**
4. **Ask**: "How many annual leaves do I get?"
5. **See answer with sources!**

---

## 🧪 Test Components (Optional)

Verify each component works:

```bash
cd backend

# Component 1: Document Loading
python document_loader.py

# Components 2-3: Preprocessing & Chunking
python preprocessing.py

# Components 4-5: Embeddings & Vector Store
python embeddings.py
```

---

## 📊 Project Structure

```
hr_knowledge_chatbot/
├── backend/                          # RAG Pipeline (10 Components)
│   ├── document_loader.py           # Component 1: Load files
│   ├── preprocessing.py             # Components 2-3: Clean & Chunk
│   ├── embeddings.py                # Components 4-5: Embed & Store
│   ├── retriever.py                 # Components 6-7: Retrieve & Context
│   ├── prompt_builder.py            # Components 8-9: Prompt & LLM
│   └── chatbot.py                   # Component 10: Orchestrator
│
├── app.py                           # FastAPI Backend
├── streamlit_app.py                 # Streamlit UI
├── requirements.txt                 # Dependencies
│
├── knowledge_base/                  # Vector DB Storage
│   └── SAMPLE_HR_POLICY_2024.txt   # Test Document
│
├── uploaded_documents/              # Temp File Storage
│
├── README.md                        # Full Documentation
├── USAGE_GUIDE.md                   # Complete Usage Guide
├── TESTING_GUIDE.md                 # Testing Guide
└── ARCHITECTURE.md                  # Architecture Overview
```

---

## 🔄 Complete Workflow

### Upload Document

```
User File → Load (Comp 1) → Clean (Comp 2) → Chunk (Comp 3)
→ Embed (Comp 4) → Store (Comp 5) → Ready!
```

### Answer Query

```
User Question → Embed (Comp 4) → Search (Comp 6)
→ Build Context (Comp 7) → Build Prompt (Comp 8)
→ Generate (Comp 9) → Answer + Sources!
```

---

## 🎓 What You've Built

✅ **10-Component RAG Pipeline**
- Document processing (load, extract, preprocess, chunk)
- Embeddings (semantic vectors, 384-dim)
- Vector database (ChromaDB with FAISS)
- Retrieval (top-K semantic search)
- LLM integration (Mistral-7B local)
- Grounded generation (no hallucination)
- Source attribution (cite documents)

✅ **Production Backend**
- FastAPI REST API with 6 endpoints
- Conversation history
- Error handling
- Configurable parameters

✅ **User-Friendly Frontend**
- Streamlit chat interface
- Document upload
- Real-time responses
- Source display

✅ **Fully Documented**
- Inline code comments
- Architecture diagrams
- Theory explanations
- Testing guides

---

## ❓ Common Issues

| Issue | Solution |
|-------|----------|
| "Backend not connecting" | Make sure FastAPI running on port 8000 |
| "LLM not responding" | Make sure Ollama running (`ollama serve`) |
| "Knowledge base empty" | Upload document via UI |
| "Slow response" | LLM inference takes 10-30s on CPU (normal) |

---

## 📖 Learn More

- **Theory**: Read `../RAG_Chatbot_Theory.md` for concepts
- **Architecture**: See `ARCHITECTURE.md` for design
- **Usage**: Read `USAGE_GUIDE.md` for detailed walkthrough
- **Testing**: See `TESTING_GUIDE.md` for test scenarios
- **Full Docs**: Read `README.md` for complete documentation

---

## 🎯 Next Steps

### Experiment
1. Upload different documents
2. Try different questions
3. Adjust parameters:
   - Chunk size (preprocessing.py)
   - Retrieval K (retriever.py)
   - Temperature (prompt_builder.py)

### Enhance
1. Add conversation memory
2. Add multiple collections
3. Add evaluation metrics
4. Create admin dashboard

### Deploy
1. Dockerize the application
2. Set up database persistence
3. Add authentication
4. Deploy to cloud

---

## 🤝 Connection to ai-labs-base

This chatbot demonstrates core concepts from the enterprise ai-labs-base:

| Component | ai-labs-base Service |
|-----------|---|
| Document processing | Embedzilla |
| Embeddings & indexing | Knowledge Base |
| Retrieval & search | MCP Server |
| Context assembly | Context Manager |
| Prompt engineering | Prompt templates |
| LLM inference | Inference Service |
| Orchestration | Ghost Operators |

---

## ✨ You're Ready!

Everything is set up and working. The chatbot is now:

✅ Loaded and running
✅ Ready for documents
✅ Ready for questions
✅ Fully functional end-to-end

**Start by uploading a document and asking questions!**

---

## 📞 Support

If something doesn't work:

1. Check the **Terminal Logs** - they're very detailed
2. See **TESTING_GUIDE.md** for debugging
3. Verify all 3 services are running
4. Try a fresh environment: `source venv/bin/activate`

---

**Happy chatting! 🚀**
