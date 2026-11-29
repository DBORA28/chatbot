# ⚡ Quick Start - Running the Chatbot with Evaluation

## 🎯 1-Minute Setup

```bash
# Navigate to project
cd /Users/ayush.rai/Documents/ai-labs-base/hr_knowledge_chatbot

# Activate environment
source backend/venv/bin/activate

# Install dependencies (one-time)
pip install fastapi uvicorn streamlit sentence-transformers chromadb requests
```

## 🚀 Run Evaluation (Choose One)

### Option A: Fast Demo (30 seconds) ⭐ START HERE

```bash
python run_evaluation.py --mode demo
```

**What you get:**
- ✓ 5 test cases executed
- ✓ Hallucination detection report
- ✓ Grounding quality scores
- ✓ Pass/Fail results
- ✓ `evaluation_report.json` with detailed analysis

---

### Option B: Full Evaluation with LLM (5-10 minutes)

**Prerequisites:**
```bash
# Install Ollama from: https://ollama.ai/
# Or if installed, start it in a separate terminal:
ollama serve
```

**Then run:**
```bash
python run_evaluation.py --mode full
```

**What you get:**
- ✓ All of Option A, PLUS
- ✓ Actual LLM-generated answers
- ✓ Real hallucination detection
- ✓ Grounding quality with actual LLM responses

---

### Option C: Run the FastAPI Backend

```bash
# Terminal 1: Start API server
uvicorn app:app --reload --port 8000

# Terminal 2 (in new terminal): Test it
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "How many annual leaves do I get?"}'
```

---

## 📊 Understanding the Output

### 1. Terminal Output Example

```
================================================================================
PHASE 1: INITIALIZING CHATBOT
================================================================================
✓ Initializing DocumentLoader...
✓ Initializing TextPreprocessor...
✓ Initializing ChunkingEngine...
✓ Initializing EmbeddingModel...
✓ Initializing VectorStore...
✓ Initializing Retriever...
✓ Initializing ContextBuilder...
✓ Initializing PromptBuilder...
✓ Initializing LLMService...
✓ Initializing HRKnowledgeChatbot...
✓ All components initialized successfully!

================================================================================
PHASE 3: RUNNING EVALUATION TESTS
Mode: DEMO
================================================================================
Running 5 test cases...

--- Test: tc_001 ---
Query: How many annual leaves do I get per year?
Description: Basic policy question
✓ PASS: All checks passed
  Hallucinating: False (severity: none)
  Grounding Score: 0.92

--- Test: tc_002 ---
Query: Can I carry over unused sick leaves?
Description: Policy negation test
✓ PASS: All checks passed
  Hallucinating: False (severity: none)
  Grounding Score: 0.88

[... more tests ...]

================================================================================
CHATBOT EVALUATION REPORT
================================================================================
Timestamp: 2024-11-29T10:30:00

RESULTS:
  Total Tests: 5
  Passed: 5 | Failed: 0
  Pass Rate: 100%

HALLUCINATION ANALYSIS:
  Hallucination Rate: 0%
  Severity Breakdown: {'high': 0, 'medium': 0, 'low': 0, 'none': 5}

GROUNDING QUALITY:
  Average Grounding Score: 0.90

RECOMMENDATIONS:
  ✓ Evaluation results are good. Continue monitoring.
================================================================================
```

### 2. JSON Report (`evaluation_report.json`)

```json
{
  "summary": {
    "total_tests": 5,
    "passed": 5,
    "failed": 0,
    "pass_rate": "100%",
    "hallucination_rate": "0%",
    "avg_grounding_score": 0.90
  },
  "results": [
    {
      "test_case_id": "tc_001",
      "query": "How many annual leaves?",
      "passed": true,
      "hallucination": {
        "is_hallucinating": false,
        "severity": "none",
        "ungrounded_count": 0
      },
      "grounding": {
        "score": 0.92,
        "quality": "high"
      }
    }
  ]
}
```

---

## 🎓 What Gets Evaluated

### ✅ Hallucination Detection
- Detects when LLM claims things NOT in documents
- Rates severity: Low / Medium / High
- Example hallucination: "30 days leave" (when docs say "20 days")

### ✅ Grounding Quality (0-1 score)
- How well answer is backed by sources
- Citation density
- Source variety
- Retrieval confidence

### ✅ Test Case Validation
- 5 built-in test cases covering:
  - Basic policy questions
  - Negation ("Cannot do X")
  - Hallucination traps
  - Semantic understanding
  - Meta questions

### ✅ Quality Metrics
- Pass rate (% tests passed)
- Coverage (% of answer from documents)
- Consistency (same question = similar answers)

---

## 🔧 Troubleshooting

### "Module not found" error
```bash
# Make sure you activated the venv
source backend/venv/bin/activate

# Check Python version
python --version  # Should be 3.10+
```

### "pdfplumber not installed"
```bash
pip install pdfplumber python-docx
```

### "LLM service not available"
```bash
# This is OK! It just means no Ollama running
# The evaluation will skip LLM tests but still run retrieval tests
# To enable LLM:
# 1. Install Ollama: https://ollama.ai/
# 2. Run: ollama pull mistral
# 3. Run: ollama serve
# 4. Re-run evaluation
```

### Results show hallucinations

**This is GOOD - it means detection is working!**

To fix:
1. 📚 Add more documents to knowledge base
2. 🎚️ Lower LLM temperature (0.1 instead of 0.3)
3. 📍 Adjust retrieval threshold (increase to 0.6)
4. 🔄 Use larger retrieval k (7 instead of 5)

---

## 📈 Expected Results

| Component | Status | Notes |
|-----------|--------|-------|
| Document Loader | ✓ Working | Loads PDF/DOCX/TXT |
| Preprocessing | ✓ Working | Cleans text |
| Chunking | ✓ Working | Creates 400-word chunks |
| Embeddings | ✓ Working | Uses all-MiniLM-L6-v2 |
| Vector Store | ✓ Working | ChromaDB local |
| Retrieval | ✓ Working | Finds relevant chunks |
| Context Builder | ✓ Working | Assembles context |
| Prompt Builder | ✓ Working | Creates structured prompt |
| LLM Service | ⚠️ Optional | Needs Ollama running |
| Evaluation | ✓ Working | Detects hallucinations |

---

## 🎯 Next Steps

### After Running Evaluation

1. **Review Report**
   ```bash
   cat evaluation_report.json | python -m json.tool
   ```

2. **Check for Hallucinations**
   - If hallucination_rate > 20%, see "Fixing Hallucinations" below

3. **Improve Knowledge Base**
   - Add more documents to cover gaps
   - Clarify ambiguous policies

4. **Optimize Parameters**
   - Experiment with chunk_size, overlap, threshold
   - See EVALUATION_GUIDE.md for detailed tuning

---

## 🛠️ Fixing Hallucinations

### Quick Fixes

**Problem: "It says 30 days leave but docs say 20"**
```python
# In run_evaluation.py, change LLM temperature:
llm_service.generate(
    prompt=prompt,
    temperature=0.1  # Lower = less creative = less hallucinations
)
```

**Problem: "Answers don't cite sources"**
```python
# In prompt_builder.py, update system prompt:
SYSTEM_PROMPT = """...
4. ALWAYS cite the source document for each fact
5. Format: "[Source: Policy.pdf] Your answer here"
"""
```

**Problem: "Retrieves irrelevant chunks"**
```python
# In run_evaluation.py, increase threshold:
retriever = Retriever(
    vector_store=vector_store,
    embeddings_model=embeddings,
    similarity_threshold=0.6  # Increase from 0.5
)
```

---

## 📚 Documentation

- **Full Guide**: `EVALUATION_GUIDE.md`
- **Architecture**: `ARCHITECTURE.md`  
- **API Examples**: `API_EXAMPLES.md`
- **Backend Docs**: `backend/*.py` (each file has docstrings)

---

## 🎬 Video Walkthrough (DIY)

```bash
# Terminal recording
# 1. Run: python run_evaluation.py --mode demo
# 2. Watch the 5 test cases run
# 3. Review results at the end
# 4. Check evaluation_report.json

# That's it! Full evaluation in 30 seconds
```

---

## 💡 Tips

✨ **Pro Tips:**
- Run evaluation after each code change to catch regressions
- Keep test cases updated as policies change
- Monitor hallucination rate over time
- Use grounding score to track improvement

🚀 **Performance:**
- Demo mode: ~30 seconds
- Full mode: ~5-10 minutes (waiting for LLM)
- Optimization: Adjust chunk_size for speed vs accuracy trade-off

📊 **Monitoring:**
- Save reports: `evaluation_report_v1.json`, `evaluation_report_v2.json`
- Compare results: `python compare_runs.py v1.json v2.json`
- Track metrics over time for trend analysis

---

**Ready to run?**
```bash
source backend/venv/bin/activate
python run_evaluation.py --mode demo
```

Enjoy! 🎉
