# Complete Testing & Integration Guide

## Overview

This guide provides test scenarios for all 10 components and the complete end-to-end pipeline.

## ✅ Testing Checklist

### Pre-Flight Checks

```bash
# 1. Check Python installation
python3 --version  # Should be 3.9+

# 2. Check virtual environment
source venv/bin/activate
which python  # Should show venv path

# 3. Check Ollama
ollama list  # Should show 'mistral'

# 4. Check imports
python -c "from backend import *; print('✓ All imports OK')"
```

### Component Testing

#### ✓ Component 1: Document Loader
```bash
cd backend
python document_loader.py
# Expected: Successfully loads sample HR policy
```

#### ✓ Components 2-3: Preprocessing & Chunking
```bash
python preprocessing.py
# Expected: Creates 8 chunks with ~50 words each, 20% overlap
```

#### ✓ Components 4-5: Embeddings & Vector Store
```bash
python embeddings.py
# Expected: Creates 4 embeddings, performs semantic search
```

### End-to-End Testing

#### ✓ Full Pipeline Test

**Terminal 1 - Ollama:**
```bash
ollama serve
# Should show: listening on 127.0.0.1:11434
```

**Terminal 2 - FastAPI:**
```bash
cd hr_knowledge_chatbot
source venv/bin/activate
uvicorn app:app --reload --port 8000
# Should show: Uvicorn running on http://0.0.0.0:8000
```

**Terminal 3 - API Testing:**
```bash
# Test health check
curl http://localhost:8000/
# Expected: {"name": "HR Knowledge Chatbot API", ...}

# Check status (empty KB)
curl http://localhost:8000/status
# Expected: {"ready": false, "documents_uploaded": 0, ...}
```

#### ✓ Document Upload Test

```bash
# Upload sample HR policy
curl -X POST \
  -F "file=@knowledge_base/SAMPLE_HR_POLICY_2024.txt" \
  http://localhost:8000/upload

# Expected response:
# {
#   "success": true,
#   "document_name": "SAMPLE_HR_POLICY_2024",
#   "chunks_created": 47,
#   "tokens_indexed": 7234,
#   "metadata": {"pages": 20, "file_type": "txt"}
# }
```

#### ✓ Query Test

```bash
# Ask a question
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "How many annual leaves do I get?"}' \
  http://localhost:8000/query

# Expected response:
# {
#   "answer": "Based on the company policy...",
#   "sources": [{
#     "document": "SAMPLE_HR_POLICY_2024.txt",
#     "relevance": 0.945,
#     "text": "Employees are entitled to 20 annual leaves..."
#   }],
#   "confidence": 0.93,
#   "chunks_used": 4,
#   "metadata": {...}
# }
```

## 📊 Test Scenarios

### Scenario 1: Well-Covered Question

**Question:** "How many annual leaves am I entitled to?"

**Expected Result:**
- Confidence: 0.9+ (very high)
- Chunks used: 4+
- Answer mentions: "20 annual leaves per fiscal year"
- Sources: Multiple ANNUAL LEAVE POLICY chunks

**Why:** Direct match in document, multiple relevant chunks

### Scenario 2: Related Question

**Question:** "What happens if I don't use my leaves?"

**Expected Result:**
- Confidence: 0.7-0.8 (moderate-high)
- Chunks used: 3-4
- Answer mentions: "forfeited", "carry over", "12 months"
- Sources: Annual Leave & Carry Over sections

**Why:** Semantic match, multiple supporting chunks

### Scenario 3: Implicit Question

**Question:** "What's the company's stance on work flexibility?"

**Expected Result:**
- Confidence: 0.6-0.8 (variable)
- Chunks used: 3-5
- Answer mentions: "work-from-home", "flexible hours"
- Sources: Work-From-Home Policy, Working Hours sections

**Why:** Requires semantic understanding, broader context

### Scenario 4: Partially Available

**Question:** "What is the paternity leave duration?"

**Expected Result:**
- Confidence: 0.8+ (high)
- Chunks used: 1-2
- Answer: "10 days paid paternity leave"
- Sources: Maternity & Paternity Leave section

**Why:** Specific information available in document

### Scenario 5: Missing Information

**Question:** "What is the cryptocurrency investment policy?"

**Expected Result:**
- Confidence: < 0.5 (low)
- Chunks used: 0 or below threshold
- Answer: "I cannot find this information in the available documents"
- Sources: None

**Why:** Information not in uploaded documents, prevents hallucination

### Scenario 6: Multiple Document Search

**After uploading 2+ documents:**

**Question:** "Compare leave policies"

**Expected Result:**
- Confidence: 0.7-0.8
- Chunks used: 5+
- Sources: Multiple documents
- Answer: Synthesizes information from both docs

**Why:** Retrieves and combines from multiple sources

## 🔧 Configuration Testing

### Test: Chunk Size Impact

```python
# Scenario A: Large chunks (800 words)
chunker = ChunkingEngine(chunk_size=800)
chunks_a = chunker.chunk(text)
# Result: Fewer, larger chunks (broader context)

# Scenario B: Small chunks (200 words)
chunker = ChunkingEngine(chunk_size=200)
chunks_b = chunker.chunk(text)
# Result: More, smaller chunks (precise retrieval)

# Observation:
# - Large chunks: Better for general context, broader answers
# - Small chunks: Better for specific, precise questions
```

### Test: Retrieval Threshold

```python
# Scenario A: Low threshold (0.3)
retriever = Retriever(vs, em, similarity_threshold=0.3)
results_a = retriever.retrieve(query)
# Result: Many chunks (3-5), including loose matches

# Scenario B: High threshold (0.7)
retriever = Retriever(vs, em, similarity_threshold=0.7)
results_b = retriever.retrieve(query)
# Result: Fewer chunks (1-2), only tight matches

# Observation:
# - Low threshold: More context, more noise
# - High threshold: Less noise, risk of missing relevant info
```

### Test: LLM Temperature

```python
# Scenario A: Deterministic (temperature=0)
response_a = llm.generate(prompt, temperature=0)
# Result: Identical response every run, no randomness

# Scenario B: Balanced (temperature=0.3)
response_b = llm.generate(prompt, temperature=0.3)
# Result: Slight variation, controlled randomness

# Scenario C: Creative (temperature=0.8)
response_c = llm.generate(prompt, temperature=0.8)
# Result: High variation, creative but less factual

# Recommendation: Use 0.3 for grounded Q&A
```

## 📈 Performance Testing

### Response Time Expectations

```
Activity                      Time        Hardware
─────────────────────────────────────────────────────
Document upload (20 pages)    5-10s       CPU
Embedding generation (47)     2-3s        CPU
Vector DB indexing            1-2s        CPU
─────────────────────────────────────────────────────
Query embedding              200ms        CPU
Vector search (K=5)          100-300ms    CPU
Context assembly              50ms        CPU
Prompt building               50ms        CPU
LLM inference (avg 50 tokens) 10-30s      CPU
Response formatting           50ms        CPU
─────────────────────────────────────────────────────
Total Query Response:         ~15-30s     CPU
```

**GPU would reduce LLM inference to 2-5 seconds**

## 🐛 Debugging Guide

### Issue: "Backend not connecting"

```bash
# Check if FastAPI is running
curl http://localhost:8000/
# If fails, start: uvicorn app:app --reload --port 8000

# Check port conflict
lsof -i :8000
# Kill process if needed: kill -9 <PID>
```

### Issue: "LLM not responding"

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags
# If fails, start: ollama serve

# Check if model exists
ollama list
# If missing: ollama pull mistral
```

### Issue: "Knowledge base empty"

```bash
# Check status
curl http://localhost:8000/status

# Try uploading document again
curl -X POST \
  -F "file=@knowledge_base/SAMPLE_HR_POLICY_2024.txt" \
  http://localhost:8000/upload

# Check if persisted
ls -la knowledge_base/
```

### Issue: "Poor answer quality"

```
1. Check retrieved chunks:
   - Query: "your question"
   - Expected to get: 4+ chunks with 0.6+ similarity
   
2. Check if documents are uploaded:
   - Use /status endpoint
   - Verify documents_uploaded > 0
   
3. Try specific questions first:
   - "How many annual leaves?" (should work perfectly)
   - If fails, KB not properly indexed
   
4. Check LLM:
   - Use simpler prompt manually
   - Verify Mistral is working
```

## ✨ Advanced Testing

### Test: Retrieval Quality

```python
# Test question
query = "How many annual leaves?"

# 1. Get embeddings
query_emb = embeddings_model.embed_text(query)

# 2. Get retrieval results
results = retriever.retrieve(query, k=5)

# Expected metrics:
# - Best match score: > 0.9
# - Chunks with 0.5+: 3-4
# - Chunks with <0.5: 1-2
# - Confidence: > 0.8
```

### Test: Hallucination Prevention

```python
# Test with missing information
query = "What is the new office location?"

# Expected:
# 1. Retrieval returns chunks with <0.5 similarity
# 2. ContextBuilder flags low confidence
# 3. LLM recognizes insufficient grounding
# 4. Response: "I cannot find this information..."

# Not expected:
# LLM should NOT make up locations
```

### Test: Source Attribution

```python
# After getting answer
answer = response["answer"]
sources = response["sources"]

# Verify:
# 1. Each source has: document, section, text, relevance
# 2. Relevance scores are 0.0-1.0
# 3. Text snippets are actual from documents
# 4. User can verify claims by reading sources
```

## 📋 Test Report Template

```markdown
# RAG Chatbot Test Report
Date: 2024-01-15
Tester: [Name]

## Component Tests
- [x] Document Loader
- [x] Preprocessing
- [x] Chunking
- [x] Embeddings
- [x] Vector Store
- [x] Retriever
- [x] Context Builder
- [x] Prompt Builder
- [x] LLM Service
- [x] Chatbot

## End-to-End Tests
- [x] Document Upload
- [x] Query Processing
- [x] Answer Generation
- [x] Source Attribution

## Test Scenarios
- [x] Well-covered question: PASS
- [x] Related question: PASS
- [x] Implicit question: PASS
- [x] Partially available: PASS
- [x] Missing information: PASS
- [x] Multiple documents: PASS

## Performance
- Document upload: 8.5s
- Query response: 22.3s
- Average accuracy: 92%

## Issues Found
1. [Issue 1]: [Description] - [Status]
2. [Issue 2]: [Description] - [Status]

## Recommendations
- [Recommendation 1]
- [Recommendation 2]

## Sign-off
[ ] Ready for production
[ ] Needs fixes
[ ] Under investigation
```

## 🎯 Success Criteria

The chatbot is working correctly when:

✅ **Document Upload**
- Files load without errors
- 47 chunks created from HR policy
- ~7200 tokens indexed
- Status shows 1 document, ready=true

✅ **Query: Well-Covered**
- "How many leaves?" returns exact answer
- Confidence > 0.9
- Chunks: 4+
- Sources attributed correctly

✅ **Query: Partial**
- Implicit questions answered with caveats
- Confidence: 0.6-0.8
- Blended information from chunks

✅ **Query: Missing**
- "Crypto policy?" returns "not found"
- Does NOT hallucinate
- Confidence < 0.5
- Zero sources

✅ **Performance**
- Document upload: < 15 seconds
- Query response: < 30 seconds
- No crashes or errors

---

## Next Steps After Testing

1. **Performance Optimization**
   - Add response caching
   - Use GPU for embeddings
   - Batch process uploads

2. **Feature Enhancements**
   - Multi-language support
   - Conversation history
   - Admin dashboard
   - Evaluation metrics

3. **Production Deployment**
   - Docker containerization
   - Database for persistence
   - Authentication
   - Monitoring & logging
   - Rate limiting
