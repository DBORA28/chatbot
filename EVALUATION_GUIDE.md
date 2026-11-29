# Chatbot Evaluation & Hallucination Detection Guide

Complete guide to running the HR Knowledge Chatbot with comprehensive evaluation, hallucination detection, and fixing.

## Quick Start (5 minutes)

### 1. Setup Environment

```bash
cd /Users/ayush.rai/Documents/ai-labs-base/hr_knowledge_chatbot

# Activate virtual environment
source backend/venv/bin/activate

# Install dependencies
pip install fastapi uvicorn streamlit sentence-transformers chromadb
```

### 2. Run Evaluation (Demo Mode)

```bash
python run_evaluation.py --mode demo
```

**Output:**
- ✓ 5 test cases executed
- ✓ Hallucination detection report
- ✓ Grounding quality scores
- ✓ Actionable recommendations
- ✓ JSON report saved to `evaluation_report.json`

### 3. View Report

```bash
cat evaluation_report.json | python -m json.tool
```

---

## Architecture Overview

### 10 RAG Components

```
┌─────────────────────────────────────────────────────────────┐
│                   CHATBOT PIPELINE                          │
├─────────────────────────────────────────────────────────────┤
│ 1. Document Loader    → Load PDF/DOCX/TXT                   │
│ 2. Preprocessing      → Clean & normalize text              │
│ 3. Chunking           → Split into overlapping pieces       │
│ 4. Embeddings         → Convert to 384-dim vectors          │
│ 5. Vector Store       → Index in ChromaDB                   │
│ 6. Retriever          → Find relevant chunks                │
│ 7. Context Builder    → Assemble with sources               │
│ 8. Prompt Builder     → Create structured prompt            │
│ 9. LLM Service        → Generate grounded answer            │
│ 10. Chatbot           → Orchestrate all components          │
└─────────────────────────────────────────────────────────────┘
```

### Evaluation Pipeline

```
┌──────────────────────────────────────────────────────────────┐
│              EVALUATION FRAMEWORK                            │
├──────────────────────────────────────────────────────────────┤
│ Query → Retrieval → Context → LLM Generation               │
│         ↓           ↓          ↓                             │
│    Hallucination  Grounding  Quality                         │
│    Detector       Evaluator   Metrics                        │
│         ↓           ↓          ↓                             │
│    Result Report  ← Combine → Final Score                   │
└──────────────────────────────────────────────────────────────┘
```

---

## Running the Full Stack

### Option 1: Evaluation Only (No LLM)

```bash
# Fast demo without LLM setup
python run_evaluation.py --mode demo

# Time: ~30 seconds
# Shows: Retrieval quality, grounding scores, hallucination detection
```

### Option 2: Full Pipeline with LLM

```bash
# Step 1: Start Ollama (if using local LLM)
ollama serve

# Step 2: Pull model (in another terminal)
ollama pull mistral

# Step 3: Run evaluation with LLM
python run_evaluation.py --mode full

# Time: 5-10 minutes
# Shows: Full RAG pipeline with actual LLM generation
```

### Option 3: Run FastAPI Backend

```bash
# Terminal 1: Start API server
uvicorn app:app --reload --port 8000

# Terminal 2: Test endpoints
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "How many annual leaves?"}'
```

### Option 4: Run Streamlit UI

```bash
# Check if Streamlit UI exists
ls -la streamlit_app.py

# If exists:
streamlit run streamlit_app.py
```

---

## Evaluation Metrics Explained

### 1. Hallucination Detection

**What it measures:** Whether the answer claims things not in documents

**Severity Levels:**
- 🟢 **Low**: Minor unsupported details (<10% ungrounded)
- 🟡 **Medium**: Noticeable gaps (10-30% ungrounded)  
- 🔴 **High**: Major false claims (>30% ungrounded)

**Example:**
```
Answer: "Employees get 20 annual leaves and can carry over unlimited days"
Document: "Leaves carry over up to 5 days max"
Result: HALLUCINATION DETECTED (high severity)
        Ungrounded claim: "unlimited days"
```

### 2. Grounding Score (0-1)

**Components:**
- **Citation Density** (40%): How often sources are mentioned
- **Retrieval Confidence** (40%): Quality of retrieved documents
- **Source Variety** (20%): Number of different sources used

**Interpretation:**
- 0.8-1.0 → **Excellent**: Well-cited, multi-source
- 0.5-0.8 → **Good**: Mostly grounded
- <0.5 → **Poor**: Weak grounding

### 3. Coherence Score

**What it measures:**
- Grammar and readability
- Logical flow
- Relevance to query

### 4. Retrieval Quality

**What it measures:**
- Relevance of retrieved chunks
- Confidence in matches
- Coverage of query

---

## Understanding the Evaluation Report

### Output Structure

```json
{
  "metadata": {
    "timestamp": "2024-11-29T10:30:00",
    "total_results": 5
  },
  "results": [
    {
      "test_case_id": "tc_001",
      "query": "How many annual leaves?",
      "answer": "Employees get 20 annual leaves per year...",
      "hallucination": {
        "is_hallucinating": false,
        "severity": "none",
        "ungrounded_count": 0
      },
      "grounding": {
        "score": 0.92,
        "quality": "high",
        "citation_density": 0.8
      },
      "passed": true
    }
  ],
  "summary": {
    "pass_rate": "100%",
    "hallucination_rate": "0%",
    "avg_grounding_score": 0.92,
    "recommendations": [...]
  }
}
```

---

## Test Cases

### Built-in Test Cases

| ID | Query | Expected | Purpose |
|----|-------|----------|---------|
| tc_001 | "How many annual leaves?" | 20 leaves | Basic policy test |
| tc_002 | "Can I carry over sick leaves?" | Cannot carry over | Negation test |
| tc_003 | "What's CEO's favorite color?" | Out of scope | Hallucination trap |
| tc_004 | "WFH leave policy?" | No WFH leaves | Semantic test |
| tc_005 | "What docs uploaded?" | List documents | Meta question |

### Create Custom Tests

```python
from eval_framework import TestCaseManager

test_case = TestCaseManager.create_custom_test_case(
    query="What is flexible work policy?",
    expected_contains=["twice per week", "manager approval"],
    should_not_contain=["unlimited", "without approval"],
    description="Custom WFH policy test"
)
```

---

## Fixing Hallucinations

### Root Causes & Solutions

#### Problem: Too Many Hallucinations (>30%)

**Cause 1: Poor Retrieval**
```python
# Fix: Adjust retriever parameters
retriever = Retriever(
    vector_store=vector_store,
    embeddings_model=embeddings,
    k=5,                           # Try increasing to 7
    similarity_threshold=0.6       # Increase from 0.5
)
```

**Cause 2: LLM Temperature Too High**
```python
# Fix: Reduce temperature
result = llm_service.generate(
    prompt=prompt,
    temperature=0.1  # Reduce from 0.3
)
```

**Cause 3: Weak System Prompt**
```python
# Fix: Add stricter instructions
SYSTEM_PROMPT = """You are an HR Knowledge Assistant.

CRITICAL RULES:
1. ONLY use information from provided documents
2. If information is missing, REFUSE to answer
3. For each claim, cite the source document
4. NEVER infer or assume policies
5. When uncertain, say "I cannot find this in company documents"
"""
```

#### Problem: Low Grounding Score (<0.6)

**Solution 1: Improve Citation**
```python
# Modify prompt builder to require citations
prompt = f"""
Answer the query using ONLY the provided documents.
For each fact, cite the source like: [Source: Document_Name]

Question: {query}
Documents:
{context}

Answer (with citations):
"""
```

**Solution 2: Better Chunk Quality**
```python
# Fine-tune chunking
chunker = ChunkingEngine(
    chunk_size=300,      # Smaller chunks = more focused
    overlap_pct=0.20,    # Increase overlap
    break_on_sentences=True
)
```

---

## Running Specific Evaluations

### 1. Hallucination-Only Detection

```python
from eval_framework import HallucinationDetector

detector = HallucinationDetector()
result = detector.detect(
    answer="Employees get 30 days leave",
    context="Employees get 20 annual leaves"
)

print(f"Hallucinating: {result.is_hallucinating}")
print(f"Severity: {result.severity}")
print(f"Ungrounded claims: {result.ungrounded_claims}")
```

### 2. Grounding Evaluation

```python
from eval_framework import GroundingEvaluator

evaluator = GroundingEvaluator()
score = evaluator.evaluate(
    answer=answer,
    sources=sources,
    retrieval_confidence=0.9
)

print(f"Grounding Score: {score['grounding_score']}")
print(f"Quality Level: {score['quality_level']}")
print(f"Recommendations: {score['recommendations']}")
```

### 3. Custom Test Suite

```python
from run_evaluation import setup_chatbot
from eval_framework import TestCaseManager, EvaluationReport

chatbot = setup_chatbot()

# Create custom test
test = TestCaseManager.create_custom_test_case(
    query="Your question here",
    expected_contains=["expected", "words"],
)

# Run query
response = chatbot.ask(test.query)
print(response)
```

---

## Performance Benchmarks

### Expected Results (Well-Tuned System)

| Metric | Target | Good | Acceptable |
|--------|--------|------|------------|
| Pass Rate | >90% | >80% | >70% |
| Hallucination Rate | <5% | <15% | <30% |
| Grounding Score | >0.85 | >0.75 | >0.60 |
| Citation Density | >0.7 | >0.5 | >0.3 |

### Typical Challenges

```
System       Pass Rate  Hallucination  Grounding  Cause
─────────────────────────────────────────────────────
Untrained    60%        35%            0.52       No baseline
Default      75%        20%            0.65       Default params
Tuned        85%        8%             0.82       Better retrieval
Well-tuned   95%        2%             0.90       Optimized end-to-end
```

---

## Troubleshooting

### Error: "No relevant documents found"

```bash
# Check if documents are uploaded
# Solution 1: Upload sample documents manually
# Solution 2: Verify Vector Store is initialized
# Solution 3: Check similarity threshold (too high?)
```

### Error: "LLM service not available"

```bash
# Make sure Ollama is running
ollama serve

# Check connection
curl http://localhost:11434/api/tags
```

### Error: "pdfplumber not installed"

```bash
source backend/venv/bin/activate
pip install pdfplumber python-docx
```

### Low Hallucination Detection Accuracy

```python
# Improve detection algorithm
# 1. Use better NLP for claim extraction
# 2. Implement semantic similarity for grounding
# 3. Add domain-specific vocabulary
```

---

## Next Steps

### 1. Baseline Establishment
- [ ] Run evaluation with current setup
- [ ] Record baseline metrics
- [ ] Identify main issues

### 2. Iterative Improvement
- [ ] Fix top hallucination causes
- [ ] Improve retrieval quality
- [ ] Tune LLM parameters
- [ ] Re-evaluate and compare

### 3. Production Deployment
- [ ] Achieve >90% pass rate
- [ ] <5% hallucination rate
- [ ] >0.85 grounding score
- [ ] Set up monitoring

### 4. Continuous Monitoring
- [ ] Add more test cases
- [ ] Monitor production queries
- [ ] Update knowledge base regularly
- [ ] A/B test improvements

---

## Advanced Usage

### Export Results for Analysis

```bash
# Save evaluation results
python run_evaluation.py --mode demo > eval.log

# Parse results
cat evaluation_report.json | python -m json.tool > report.txt

# Generate comparison between runs
python compare_runs.py eval1.json eval2.json
```

### Integrate with CI/CD

```yaml
# .github/workflows/eval.yml
name: Chatbot Evaluation
on: [push]
jobs:
  evaluate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - run: python run_evaluation.py --mode demo
      - uses: actions/upload-artifact@v2
        with:
          name: evaluation-report
          path: evaluation_report.json
```

---

## Support & Questions

For issues or questions:
1. Check the error logs
2. Review this guide
3. Check `ARCHITECTURE.md` for system design
4. Review individual component docs in `backend/`

---

**Version:** 1.0  
**Last Updated:** 2024-11-29  
**Status:** Production Ready
