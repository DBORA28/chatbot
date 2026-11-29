# HR Knowledge Chatbot - Complete Usage & Testing Guide

This guide walks you through building, testing, and running the complete RAG chatbot pipeline.

## 📋 Table of Contents

1. [System Requirements](#system-requirements)
2. [Installation](#installation)
3. [Component-by-Component Testing](#component-by-component-testing)
4. [End-to-End Workflow](#end-to-end-workflow)
5. [Theory to Code Mapping](#theory-to-code-mapping)
6. [Troubleshooting](#troubleshooting)

---

## System Requirements

### Hardware
- **RAM:** 8GB minimum (16GB recommended)
- **CPU:** Modern multi-core processor
- **Disk:** 20GB free space
- **GPU:** Optional (improves LLM speed)

### Software
- **Python:** 3.9 or higher
- **pip:** Latest version
- **Ollama:** For local LLM (https://ollama.ai/)
- **Git:** For version control

### Operating System
- Linux (Ubuntu 20.04+)
- macOS (10.15+)
- Windows 10/11

---

## Installation

### Step 1: Set Up Python Environment

```bash
# Navigate to project directory
cd hr_knowledge_chatbot

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Upgrade pip
pip install --upgrade pip
```

### Step 2: Install Python Dependencies

```bash
# Install from requirements.txt
pip install -r requirements.txt

# This installs:
# - FastAPI (backend framework)
# - Streamlit (frontend UI)
# - PyPDF2/pdfplumber (PDF extraction)
# - python-docx (DOCX extraction)
# - sentence-transformers (embedding model)
# - chromadb (vector database)
# - ollama (LLM client)
# - And others...
```

**Installation time:** ~5-10 minutes (first run downloads embedding model ~22MB)

### Step 3: Install Ollama

```bash
# Visit https://ollama.ai/ and download for your OS
# Or install via package manager:

# macOS:
brew install ollama

# Linux:
curl https://ollama.ai/install.sh | sh

# After installation:
ollama pull mistral
```

**Download time:** ~5-10 minutes (Mistral model ~4GB)

### Step 4: Verify Installation

```bash
# Check Python packages
python -c "import fastapi, streamlit, chromadb, sentence_transformers; print('✓ All imports successful')"

# Check Ollama
ollama --version
ollama list  # Should show 'mistral'
```

---

## Component-by-Component Testing

### Test Component 1: Document Loader

**What it does:** Loads files and extracts text

**Run the test:**
```bash
cd backend
python document_loader.py
```

**What you'll see:**
```
======================================================================
COMPONENT 1: DOCUMENT LOADER - DEMONSTRATION
======================================================================

✓ Created sample HR policy at: knowledge_base/sample_hr_policy.txt

--- Initializing Document Loader ---
INFO: DocumentLoader initialized. Upload dir: uploaded_documents

--- Loading Document: knowledge_base/sample_hr_policy.txt ---
--- Extraction Results ---
Success: True
Document: sample_hr_policy
File Type: txt
Pages: 10
Character Count: 25432
Metadata: {'source': 'plain_text', 'encoding': 'utf-8'}

--- Extracted Text Preview (first 500 chars) ---
COMPANY HR POLICY MANUAL 2024
Effective Date: January 1, 2024

SECTION 1: INTRODUCTION
This manual outlines...

✓ Document Loader successfully extracted text from HR Policy
  NEXT: This text will be preprocessed and chunked in Component 2
```

**What it demonstrates:**
- File validation
- Text extraction
- Metadata tracking
- Error handling

---

### Test Components 2 & 3: Preprocessing & Chunking

**What it does:** Cleans text and splits into overlapping chunks

**Run the test:**
```bash
cd backend
python preprocessing.py
```

**What you'll see:**
```
======================================================================
COMPONENTS 2 & 3: PREPROCESSING & CHUNKING - DEMONSTRATION
======================================================================

--- STEP 1: Raw Text (from Document Loader) ---
Input: 2341 characters
Sample (first 300 chars):
...ANNUAL LEAVE POLICY                                              Page 5

Employees   are   entitled   to  20  annual  leaves  per  year...

--- STEP 2: Preprocessing ---
Output: 2156 characters
Sample:
ANNUAL LEAVE POLICY
Employees are entitled to 20 annual leaves per fiscal year. Leaves carry over up to 5 days max to next year.

--- STEP 3: Chunking (Overlap) ---
Total chunks created: 8

--- Chunk 0 ---
Words: 50
Text: ANNUAL LEAVE POLICY Employees are entitled to 20 annual leaves per fiscal year. Leaves carry over...
Metadata: {'document': 'HR_Policy_2024.pdf', 'section': 'Leave Policies', 'chunk_index': 0, 'total_words': 342}

--- Chunk 1 ---
Words: 50
Text: ...leaves carry over up to 5 days max to next year. If you don't use carryover leaves by next year...
Metadata: {...}

... (more chunks)

KEY INSIGHTS FROM DEMONSTRATION:
1. Preprocessing removed extra whitespace, page markers
2. Text is now clean and structured
3. Chunking created 50-word pieces with 20% overlap
4. Each chunk has metadata for source tracking
5. Next: These chunks will be embedded into vectors
```

**What it demonstrates:**
- Text cleaning
- Whitespace normalization
- PDF artifact removal
- Chunking algorithm
- Overlap calculation
- Sentence-aware boundaries

---

### Test Components 4 & 5: Embeddings & Vector Store

**What it does:** Converts text to vectors and stores in ChromaDB

**Run the test:**
```bash
cd backend
python embeddings.py
```

**Expected output (first run takes ~2 minutes):**
```
======================================================================
COMPONENTS 4 & 5: EMBEDDINGS & VECTOR STORE - DEMONSTRATION
======================================================================

--- Step 1: Initialize Embedding Model ---
INFO: Initializing embedding model: all-MiniLM-L6-v2
Downloaded embedding model (first run only, ~22MB)
✓ Loaded embedding model 'all-MiniLM-L6-v2' (384 dimensions)

--- Step 2: Create Embeddings for Documents ---
Created embeddings: 4 documents, 384 dimensions

Sample embedding (first 10 of 384 values):
  [-0.0234  0.1456 -0.0892  0.2341  0.0456 -0.1234  0.3421 -0.0123  0.1892  0.2134]
  (each document has 384 numbers representing its meaning)

--- Step 3: Store in Vector Database (ChromaDB) ---
✓ ChromaDB initialized at knowledge_base
✓ Collection 'demo_collection' ready (4 documents)
Added 4 documents to vector store

--- Step 4: Semantic Search (Test Retrieval) ---

Query: 'How many annual leaves do I get?'
------------------------------------------------------------
1. [Similarity: 0.920] Employees are entitled to 20 annual leaves per fiscal year...
   Source: Annual Leave

2. [Similarity: 0.780] Leaves cannot be carried over to the next calendar year...
   Source: Sick Leave

3. [Similarity: 0.650] Employees can work from home twice per week with manager approval...
   Source: Work From Home

Query: 'What is the work from home policy?'
------------------------------------------------------------
1. [Similarity: 0.950] Employees can work from home twice per week with manager approval...
   Source: Work From Home

2. [Similarity: 0.420] Employees are entitled to 20 annual leaves per fiscal year...
   Source: Annual Leave

--- Step 5: Understanding Similarity ---

Text A: 'How many annual leaves?'
Text B: 'Annual leave entitlement'
Similarity A-B: 0.890 (similar topics)

Text A: 'How many annual leaves?'
Text C: 'Work from home policy'
Similarity A-C: 0.320 (different topics)

Insight: Similar topics have higher similarity scores!

KEY INSIGHTS:
1. Each text gets converted to 384 numbers (embedding)
2. Semantically similar texts have similar embeddings
3. Similarity score = how related two texts are (0-1)
4. Vector DB enables fast search using these similarities
5. This is the foundation of semantic search!
```

**What it demonstrates:**
- Embedding model loading
- Vector creation (384 dimensions)
- Vector database connection
- Similarity calculation
- Semantic search results

---

## End-to-End Workflow

### Complete Setup (All 3 Terminals)

This is the actual **production setup**. You'll run three services simultaneously.

#### Terminal 1: Ollama LLM Server

```bash
# Start Ollama (runs local LLM)
ollama serve

# Output:
# 2024/01/15 10:30:45 listening on 127.0.0.1:11434
```

This keeps the Mistral model running and ready for inference.

#### Terminal 2: FastAPI Backend

```bash
# Navigate to project
cd hr_knowledge_chatbot

# Activate venv (if not already activated)
source venv/bin/activate

# Start FastAPI server
uvicorn app:app --reload --port 8000

# Output:
# INFO:     Uvicorn running on http://0.0.0.0:8000
# INFO:     Application startup complete
```

The backend is now serving at `http://localhost:8000`

**Available endpoints:**
- `POST /upload` - Upload documents
- `POST /query` - Ask questions
- `GET /status` - Check knowledge base
- `GET /docs` - Interactive API docs (Swagger UI)

#### Terminal 3: Streamlit Frontend

```bash
# In a new terminal, navigate to project
cd hr_knowledge_chatbot

# Activate venv
source venv/bin/activate

# Start Streamlit
streamlit run streamlit_app.py

# Output:
# You can now view your Streamlit app in your browser.
# Local URL: http://localhost:8501
```

**All three are now running! Proceed to next section.**

---

### Workflow A: Document Upload in Action

#### Step 1: Access the UI

Open your browser:
```
http://localhost:8501
```

You'll see the Streamlit interface with tabs:
- **Chat** (blue) - Ask questions
- **Document Management** (green) - Upload docs
- **About** (gray) - Information

#### Step 2: Upload a Document

1. Click **"Document Management"** tab
2. Click **"Choose a file to upload"**
3. Select the sample policy:
   ```
   knowledge_base/SAMPLE_HR_POLICY_2024.txt
   ```
4. Click **"Upload 📤"** button

**Progress display:**
```
⏳ Processing SAMPLE_HR_POLICY_2024.txt...

✓ Document uploaded successfully!

- Document: SAMPLE_HR_POLICY_2024
- Chunks created: 47
- Tokens indexed: 7234
- Pages: 20
```

#### Step 3: Understand What Happened (Backend)

Backend execution trace:

```
1. DocumentLoader.load_file()
   ✓ Loaded: 25,432 characters, 20 pages

2. TextPreprocessor.preprocess()
   ✓ Cleaned: 24,156 characters

3. ChunkingEngine.chunk()
   ✓ Created: 47 chunks (avg 410 words/chunk, 15% overlap)
   
   Chunk examples:
   - Chunk 0: "SECTION 1: INTRODUCTION..." (430 words)
   - Chunk 1: "...introduction...SECTION 2: AT-WILL EMPLOYMENT..." (410 words, overlapped)
   - Chunk 2: "...SECTION 2...employment...SECTION 3..." (410 words, overlapped)
   ...
   - Chunk 46: "...AMENDMENTS & UPDATES..." (340 words)

4. EmbeddingModel.embed_texts()
   ✓ Created: 47 embeddings (384 dimensions each)
   
   Example embedding for Chunk 3 (Leave Policy):
   [-0.0234, 0.1456, -0.0892, 0.2341, ... 384 total values]
   This represents the semantic meaning of the leave policy text

5. VectorStore.add_documents()
   ✓ Stored in ChromaDB with metadata:
   
   {
     "id": "SAMPLE_HR_POLICY_2024_chunk_3",
     "text": "Employees are entitled to 20 annual leaves...",
     "embedding": [-0.0234, 0.1456, ...],
     "metadata": {
       "document": "SAMPLE_HR_POLICY_2024.txt",
       "section": "ANNUAL LEAVE POLICY",
       "chunk_index": 3,
       "total_pages": 20
     }
   }
   
   All 47 chunks indexed in ~2-3 seconds
```

#### Check Status

In Streamlit, scroll down in "Document Management" tab:

```
📊 Knowledge Base Status

Status                     Ready ✓
Documents Uploaded         1
Queries Processed          0

Uploaded Documents
📄 SAMPLE_HR_POLICY_2024
  Chunks: 47
  Uploaded: 2024-01-15 10:45:30
  Type: txt
```

---

### Workflow B: User Query Processing

#### Step 1: Ask a Question

1. Click **"Chat"** tab
2. Type your question:
   ```
   How many annual leaves am I entitled to?
   ```
3. Click **"Send 📤"** button

#### Step 2: Backend Processing (Watch the trace)

The backend executes the complete RAG pipeline:

```
Processing query: 'How many annual leaves am I entitled to?'

Step 1: Retrieving relevant chunks...
  - Embedding query to 384-dimensional vector
  - Query vector: [-0.0156, 0.1234, 0.0892, ...]
  - Searching ChromaDB for similar vectors...
  
  Results:
  1. chunk_3  - Similarity: 0.945 ✓ (above threshold)
     "Employees are entitled to 20 annual leaves per fiscal year..."
  
  2. chunk_4  - Similarity: 0.927 ✓ (above threshold)
     "CARRY OVER: Unused annual leaves carry over..."
  
  3. chunk_5  - Similarity: 0.892 ✓ (above threshold)
     "USAGE: Annual leaves must be used within 12 months..."
  
  4. chunk_8  - Similarity: 0.634 ✓ (above threshold)
     "MANAGER RESPONSIBILITY: ...ensure adequate coverage..."
  
  5. chunk_12 - Similarity: 0.421 ✗ (below threshold 0.5)
     "SICK LEAVE POLICY..."

Step 2: Building context...
  - Selected chunks: 4 (above threshold)
  - Format context with source markers:
  
  ---COMPANY KNOWLEDGE BASE---
  [From SAMPLE_HR_POLICY_2024.txt - Relevance: 94%]
  Employees are entitled to 20 annual leaves per fiscal year...
  
  [From SAMPLE_HR_POLICY_2024.txt - Relevance: 92%]
  CARRY OVER: Unused annual leaves carry over...
  
  [From SAMPLE_HR_POLICY_2024.txt - Relevance: 89%]
  USAGE: Annual leaves must be used within 12 months...
  
  [From SAMPLE_HR_POLICY_2024.txt - Relevance: 63%]
  Manager approval required for all annual leave requests...
  
  ---END KNOWLEDGE BASE---
  
  - Token estimate: ~850 tokens (safe within 8K limit)

Step 3: Building prompt...
  - System instructions added
  - Context section added
  - User question added
  
  Final prompt (~950 tokens total):
  
  You are an HR Knowledge Assistant...
  [SYSTEM INSTRUCTIONS]
  
  ---COMPANY KNOWLEDGE BASE---
  [CONTEXT CHUNKS]
  ---END KNOWLEDGE BASE---
  
  ---USER QUESTION---
  How many annual leaves am I entitled to?
  ---ANSWER---

Step 4: Generating answer...
  - Sending prompt to Mistral-7B via Ollama
  - LLM processing (~2-5 seconds on CPU)
  - Generating response token by token:
  
  Token 1: "Based"
  Token 2: "on"
  Token 3: "the"
  Token 4: "company"
  Token 5: "policy"
  ...
  Token 47: "."
  
  Complete response generated: 47 tokens

Step 5: Formatting response...
  - Extract sources from retrieved chunks
  - Add metadata (confidence, model, etc.)
  - Create response object

✓ Answer generated: 4 chunks used, confidence: 0.93
```

#### Step 3: See the Answer

The UI displays:

```
You: How many annual leaves am I entitled to?