# FastAPI Backend - Real-World Usage Examples

This guide shows practical examples of using the 6 endpoints with real data.

## Table of Contents
1. [Before You Start](#before-you-start)
2. [Complete Workflow Example](#complete-workflow-example)
3. [Individual Endpoint Examples](#individual-endpoint-examples)
4. [Error Scenarios](#error-scenarios)
5. [Performance Testing](#performance-testing)
6. [Integration with Different Clients](#integration-with-different-clients)

---

## Before You Start

### **Ensure Backend is Running**

```bash
# Terminal 1: Ollama
ollama serve

# Terminal 2: FastAPI
cd hr_knowledge_chatbot
source venv/bin/activate
uvicorn app:app --reload --port 8000

# Terminal 3: Test (commands below)
```

### **Verify Connection**

```bash
curl http://localhost:8000/
# Should return API info
```

---

## Complete Workflow Example

This shows a complete interaction from start to finish.

### **Step 1: Health Check**

```bash
curl http://localhost:8000/
```

**Output:**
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

### **Step 2: Check Initial Status**

```bash
curl http://localhost:8000/status
```

**Output (KB empty):**
```json
{
  "ready": false,
  "documents_uploaded": 0,
  "conversation_history_length": 0,
  "documents": []
}
```

### **Step 3: Upload HR Policy Document**

```bash
curl -X POST \
  -F "file=@/Users/ayush.rai/Documents/ai-labs-base/hr_knowledge_chatbot/knowledge_base/SAMPLE_HR_POLICY_2024.txt" \
  http://localhost:8000/upload
```

**Output (Success):**
```json
{
  "success": true,
  "document_name": "SAMPLE_HR_POLICY_2024",
  "chunks_created": 47,
  "tokens_indexed": 7234,
  "metadata": {
    "pages": 20,
    "file_type": "txt"
  }
}
```

**What Happened Behind the Scenes:**
```
1. DocumentLoader extracted: 25,432 characters of text
2. TextPreprocessor cleaned: 24,156 characters
3. ChunkingEngine created: 47 chunks (avg 410 words each)
4. EmbeddingModel created: 47 embeddings (384-dim vectors)
5. VectorStore indexed: All chunks in ChromaDB
   - Total tokens: ~7,234
   - Avg chunk tokens: ~154
   - Searchable: Yes
```

### **Step 4: Verify Status After Upload**

```bash
curl http://localhost:8000/status
```

**Output (KB ready):**
```json
{
  "ready": true,
  "documents_uploaded": 1,
  "conversation_history_length": 0,
  "documents": [
    {
      "name": "SAMPLE_HR_POLICY_2024",
      "chunks": 47,
      "uploaded_at": "2024-11-28T14:30:45.123456",
      "metadata": {
        "pages": 20,
        "source_type": "txt"
      }
    }
  ]
}
```

### **Step 5: Ask Questions (Different Scenarios)**

#### **5a: Well-Covered Question**

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "How many annual leaves am I entitled to?"}' \
  http://localhost:8000/query
```

**Output:**
```json
{
  "answer": "Based on the company policy, you are entitled to 20 annual leaves per fiscal year. Unused leaves can carry over up to 5 days max to the next year.",
  "sources": [
    {
      "document": "SAMPLE_HR_POLICY_2024.txt",
      "page": "N/A",
      "section": "ANNUAL LEAVE POLICY",
      "relevance": 0.945,
      "text": "ENTITLEMENT: Employees are entitled to 20 annual leaves per fiscal year (April - March)..."
    },
    {
      "document": "SAMPLE_HR_POLICY_2024.txt",
      "page": "N/A",
      "section": "ANNUAL LEAVE POLICY",
      "relevance": 0.927,
      "text": "CARRY OVER: Unused annual leaves carry over to the next fiscal year up to a maximum of 5 days..."
    }
  ],
  "confidence": 0.936,
  "query": "How many annual leaves am I entitled to?",
  "chunks_used": 4,
  "metadata": {
    "retrieval_confidence": 0.936,
    "best_match_score": 0.945,
    "tokens_generated": 47,
    "model": "mistral"
  }
}
```

**Analysis:**
- Confidence: 0.936 (93.6%) - EXCELLENT
- Chunks used: 4 - Good coverage
- Sources: 2 cited - Proper attribution
- Answer quality: Specific and accurate

#### **5b: Related But Different Question**

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "What happens to my leaves if I do not use them?"}' \
  http://localhost:8000/query
```

**Output:**
```json
{
  "answer": "According to the company policy, unused annual leaves carry over to the next fiscal year up to a maximum of 5 days. Any leaves beyond 5 days at the end of the fiscal year are forfeited. Leaves not used within 12 months of accrual are also forfeited and cannot be carried to the following year.",
  "sources": [
    {
      "relevance": 0.912,
      "text": "CARRY OVER: Unused annual leaves carry over to the next fiscal year..."
    },
    {
      "relevance": 0.891,
      "text": "USAGE: Annual leaves must be used within 12 months of accrual..."
    }
  ],
  "confidence": 0.901,
  "chunks_used": 3,
  "metadata": {
    "best_match_score": 0.912,
    "tokens_generated": 52
  }
}
```

**Analysis:**
- Confidence: 0.901 (90.1%) - Very good
- Semantic match: Good (not exact keywords but related meaning)
- Multiple chunks: Blends information from different sections

#### **5c: Implicit/Nuanced Question**

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "Can I work from home and how often?"}' \
  http://localhost:8000/query
```

**Output:**
```json
{
  "answer": "Yes, you can work from home. Employees are allowed to work from home up to 2 days per week. However, manager approval is required for all work-from-home arrangements. Approval may be granted on a trial basis initially.",
  "sources": [
    {
      "section": "WORK-FROM-HOME POLICY",
      "relevance": 0.956,
      "text": "FREQUENCY: Employees are allowed to work from home up to 2 days per week..."
    },
    {
      "section": "WORK-FROM-HOME POLICY",
      "relevance": 0.934,
      "text": "APPROVAL: Manager approval is required for all work-from-home arrangements..."
    }
  ],
  "confidence": 0.945,
  "chunks_used": 3
}
```

**Analysis:**
- Confidence: 0.945 (94.5%) - Excellent
- Complex query: Properly understood and answered
- Multiple aspects: Covered both "can I" and "how often"

#### **5d: Missing Information Query**

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the company cryptocurrency investment policy?"}' \
  http://localhost:8000/query
```

**Output:**
```json
{
  "answer": "I cannot find information about cryptocurrency investment policy in the available company documents. For this question, please contact the Finance or HR department directly.",
  "sources": [],
  "confidence": 0.0,
  "query": "What is the company cryptocurrency investment policy?",
  "chunks_used": 0,
  "metadata": {
    "retrieval_confidence": 0.0,
    "best_match_score": 0.31,
    "tokens_generated": 25
  }
}
```

**Analysis:**
- Confidence: 0.0 - Correctly identified as not available
- Sources: Empty - No false attribution
- NO HALLUCINATION - Correctly refuses to invent answer
- Best match score: 0.31 - Below threshold (0.5)

**Why this works:**
```
1. Retriever searched for crypto-related chunks
2. Best match: "Investment policy" section (relevance: 0.31)
3. 0.31 < 0.5 (threshold) → Below threshold
4. LLM instructed: "If not found, say so"
5. Result: Honest answer (no hallucination)
```

### **Step 6: Check Conversation History**

```bash
curl http://localhost:8000/conversation-history
```

**Output:**
```json
{
  "history": [
    {
      "query": "How many annual leaves am I entitled to?",
      "answer": "Based on the company policy...",
      "timestamp": "2024-11-28T14:35:12.345678",
      "conversation_id": "web_ui",
      "chunks_used": 4,
      "confidence": 0.936
    },
    {
      "query": "What happens to my leaves if I do not use them?",
      "answer": "According to the company policy, unused annual...",
      "timestamp": "2024-11-28T14:36:45.123456",
      "conversation_id": "web_ui",
      "chunks_used": 3,
      "confidence": 0.901
    },
    {
      "query": "Can I work from home and how often?",
      "answer": "Yes, you can work from home. Employees are...",
      "timestamp": "2024-11-28T14:37:30.654321",
      "conversation_id": "web_ui",
      "chunks_used": 3,
      "confidence": 0.945
    },
    {
      "query": "What is the company cryptocurrency investment policy?",
      "answer": "I cannot find information about...",
      "timestamp": "2024-11-28T14:38:15.987654",
      "conversation_id": "web_ui",
      "chunks_used": 0,
      "confidence": 0.0
    }
  ],
  "total_queries": 4
}
```

---

## Individual Endpoint Examples

### **Endpoint 1: GET / (Root)**

#### **What it does:**
Returns API information and available endpoints

#### **When to use:**
- Verify API is running
- Get endpoint list
- Check API version

#### **Example:**
```bash
curl http://localhost:8000/
```

#### **Response:**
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

**Use case:** Checking if backend is accessible before using other endpoints

---

### **Endpoint 2: POST /upload**

#### **What it does:**
Uploads a document and indexes it in the knowledge base

#### **When to use:**
- Load new HR documents
- Update policy documents
- Add new knowledge sources

#### **Example 1: Upload single file**

```bash
curl -X POST \
  -F "file=@HR_Policy.pdf" \
  http://localhost:8000/upload
```

#### **Example 2: Upload with error handling (Python)**

```python
import requests
from pathlib import Path

def upload_hr_document(file_path):
    """Upload HR document with error handling."""
    
    # Validate file exists
    if not Path(file_path).exists():
        print(f"Error: File not found: {file_path}")
        return None
    
    # Validate file size
    file_size_mb = Path(file_path).stat().st_size / (1024 * 1024)
    if file_size_mb > 50:
        print(f"Error: File too large ({file_size_mb:.1f}MB > 50MB)")
        return None
    
    # Upload
    try:
        with open(file_path, "rb") as f:
            files = {"file": f}
            response = requests.post(
                "http://localhost:8000/upload",
                files=files,
                timeout=30
            )
        
        if response.status_code == 200:
            result = response.json()
            if result["success"]:
                print(f"✓ Uploaded: {result['document_name']}")
                print(f"  - Chunks: {result['chunks_created']}")
                print(f"  - Tokens: {result['tokens_indexed']}")
                return result
            else:
                print(f"✗ Upload failed: {result.get('error')}")
        else:
            print(f"✗ Server error: {response.status_code}")
    
    except requests.exceptions.Timeout:
        print("Error: Upload timeout (file too large?)")
    except Exception as e:
        print(f"Error: {str(e)}")
    
    return None

# Usage
result = upload_hr_document("HR_Policy.pdf")
if result:
    print(f"Successfully indexed {result['chunks_created']} chunks")
```

#### **Response breakdown:**

```json
{
  "success": true,                  // ← Upload successful
  "document_name": "HR_Policy",    // ← Doc name (without extension)
  "chunks_created": 47,            // ← Number of chunks created
  "tokens_indexed": 7234,          // ← Total tokens indexed
  "metadata": {                    // ← File metadata
    "pages": 20,                   // ← Number of pages
    "file_type": "pdf"             // ← File format
  }
}
```

---

### **Endpoint 3: POST /query**

#### **What it does:**
Process user query and return grounded answer with sources

#### **When to use:**
- Answer HR policy questions
- Get information with citations
- Main interaction endpoint

#### **Example 1: Simple query**

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "How many leaves?"}' \
  http://localhost:8000/query
```

#### **Example 2: Query with timeout handling (Python)**

```python
import requests

def ask_question(question, timeout=60):
    """Ask question with timeout handling."""
    
    try:
        response = requests.post(
            "http://localhost:8000/query",
            json={"query": question},
            timeout=timeout
        )
        
        if response.status_code == 200:
            return response.json()
        
        elif response.status_code == 400:
            # Knowledge base not ready
            error = response.json()
            print(f"Error: {error['detail']}")
        
        elif response.status_code == 422:
            # Validation error
            error = response.json()
            print(f"Invalid request: {error}")
        
        else:
            print(f"Server error: {response.status_code}")
    
    except requests.exceptions.Timeout:
        print(f"Query timeout after {timeout}s (normal for CPU LLM)")
    except requests.exceptions.ConnectionError:
        print("Connection error: Backend not running?")
    except Exception as e:
        print(f"Error: {str(e)}")
    
    return None

# Usage
answer_data = ask_question("How many annual leaves do I get?")
if answer_data:
    print(f"Answer: {answer_data['answer']}")
    print(f"Confidence: {answer_data['confidence']:.0%}")
    print(f"Sources: {answer_data['chunks_used']}")
```

#### **Response breakdown:**

```json
{
  "answer": "...",                           // ← Generated answer
  "sources": [                               // ← Source citations
    {
      "document": "HR_Policy.pdf",           // ← Document name
      "relevance": 0.945,                    // ← Relevance score (0-1)
      "text": "..."                          // ← Quoted text from doc
    }
  ],
  "confidence": 0.93,                        // ← Overall confidence (0-1)
  "query": "...",                            // ← Original query
  "chunks_used": 4,                          // ← Number of chunks used
  "metadata": {                              // ← Additional data
    "retrieval_confidence": 0.93,            // ← Retrieval quality
    "best_match_score": 0.945,               // ← Best chunk score
    "tokens_generated": 47,                  // ← Response tokens
    "model": "mistral"                       // ← LLM used
  }
}
```

---

### **Endpoint 4: GET /status**

#### **What it does:**
Returns knowledge base status

#### **When to use:**
- Check if KB is ready
- Get document list
- Monitor indexing

#### **Example:**

```bash
curl http://localhost:8000/status
```

#### **Response:**

```json
{
  "ready": true,
  "documents_uploaded": 1,
  "documents": [
    {
      "name": "HR_Policy_2024",
      "chunks": 47,
      "uploaded_at": "2024-11-28T14:30:45.123456",
      "metadata": {
        "pages": 20,
        "source_type": "pdf"
      }
    }
  ],
  "conversation_history_length": 5
}
```

---

### **Endpoint 5: POST /clear**

#### **What it does:**
Clears all documents and resets KB

#### **When to use:**
- Reset KB for testing
- Remove outdated documents
- Start fresh

#### **Example:**

```bash
# Confirm before clearing
read -p "Clear knowledge base? (yes/no) " confirm

if [ "$confirm" = "yes" ]; then
    curl -X POST http://localhost:8000/clear
    echo "KB cleared"
fi
```

#### **Response:**

```json
{
  "success": true
}
```

---

### **Endpoint 6: GET /conversation-history**

#### **What it does:**
Returns all queries and responses

#### **When to use:**
- Analyze chatbot performance
- Debug conversations
- Get query statistics

#### **Example (Python):**

```python
import requests

response = requests.get("http://localhost:8000/conversation-history")
history = response.json()

print(f"Total queries: {history['total_queries']}")
print("\nQuery log:")

for i, entry in enumerate(history['history'], 1):
    print(f"\n{i}. Q: {entry['query']}")
    print(f"   A: {entry['answer'][:100]}...")
    print(f"   Confidence: {entry['confidence']:.0%}")
    print(f"   Chunks: {entry['chunks_used']}")
    print(f"   Time: {entry['timestamp']}")
```

---

## Error Scenarios

### **Scenario 1: KB Not Ready**

```bash
# Without uploading first
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "How many leaves?"}' \
  http://localhost:8000/query
```

**Response:**
```json
{
  "detail": "No documents uploaded. Please upload HR policy documents first."
}
```

**Status Code:** 400 Bad Request

**Fix:**
```bash
# Upload document first
curl -X POST -F "file=@HR_Policy.pdf" http://localhost:8000/upload
```

---

### **Scenario 2: Invalid Query**

```bash
# Empty query
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": ""}' \
  http://localhost:8000/query
```

**Response:**
```json
{
  "detail": [
    {
      "loc": ["body", "query"],
      "msg": "ensure this value has at least 1 character",
      "type": "value_error.string.too_short"
    }
  ]
}
```

**Status Code:** 422 Unprocessable Entity

**Fix:**
```bash
# Provide non-empty query
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the sick leave policy?"}' \
  http://localhost:8000/query
```

---

### **Scenario 3: Backend Not Running**

```bash
curl http://localhost:8000/
```

**Error:**
```
curl: (7) Failed to connect to localhost port 8000: Connection refused
```

**Fix:**
```bash
# Start FastAPI backend
uvicorn app:app --reload --port 8000
```

---

### **Scenario 4: LLM Timeout**

```bash
# Query times out (LLM taking too long)
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "Long question..."}' \
  http://localhost:8000/query
```

**Error:**
```
curl: (28) Operation timeout. The timeout specified has expired.
```

**Why:** LLM inference takes 10-30s on CPU (normal)

**Fix:**
```bash
# Increase timeout in curl
curl --max-time 60 ...

# Or use Python requests
requests.post(..., timeout=60)
```

---

## Performance Testing

### **Test 1: Measure Upload Speed**

```python
import time
import requests

def measure_upload_speed(file_path):
    """Measure how long upload takes."""
    
    start = time.time()
    
    with open(file_path, "rb") as f:
        response = requests.post(
            "http://localhost:8000/upload",
            files={"file": f}
        )
    
    duration = time.time() - start
    
    if response.status_code == 200:
        result = response.json()
        print(f"Upload time: {duration:.1f}s")
        print(f"Chunks: {result['chunks_created']}")
        print(f"Speed: {result['chunks_created']/duration:.1f} chunks/sec")
    
    return duration

measure_upload_speed("HR_Policy.pdf")
```

**Expected Results:**
```
Upload time: 8.5s
Chunks: 47
Speed: 5.5 chunks/sec
```

---

### **Test 2: Measure Query Response Time**

```python
import time
import requests

def measure_query_speed(question):
    """Measure query response time."""
    
    start = time.time()
    
    response = requests.post(
        "http://localhost:8000/query",
        json={"query": question},
        timeout=60
    )
    
    duration = time.time() - start
    
    if response.status_code == 200:
        result = response.json()
        print(f"Total time: {duration:.1f}s")
        print(f"Confidence: {result['confidence']:.0%}")
        print(f"Chunks used: {result['chunks_used']}")
    
    return duration

measure_query_speed("How many annual leaves do I get?")
```

**Expected Results:**
```
Total time: 22.5s
  - Embedding query: ~0.2s
  - Vector search: ~0.3s
  - Context building: ~0.1s
  - Prompt building: ~0.1s
  - LLM inference: ~21.8s (most time here)
  - Response formatting: ~0.05s

Confidence: 93%
Chunks used: 4
```

---

### **Test 3: Concurrent Requests**

```python
import requests
import threading
import time

def concurrent_queries(num_queries=5):
    """Test multiple concurrent queries."""
    
    questions = [
        "How many annual leaves?",
        "What about sick leaves?",
        "Can I work from home?",
        "What is maternity leave?",
        "How do I request leave?"
    ] * (num_queries // 5)
    
    start = time.time()
    responses = []
    
    def make_query(q):
        try:
            r = requests.post(
                "http://localhost:8000/query",
                json={"query": q},
                timeout=60
            )
            responses.append(r.status_code)
        except Exception as e:
            responses.append(str(e))
    
    # Create threads
    threads = []
    for q in questions[:num_queries]:
        t = threading.Thread(target=make_query, args=(q,))
        threads.append(t)
        t.start()
    
    # Wait for all
    for t in threads:
        t.join()
    
    duration = time.time() - start
    
    successes = [r for r in responses if r == 200]
    print(f"Completed {len(successes)}/{len(responses)} queries in {duration:.1f}s")
    print(f"Average time per query: {duration/len(responses):.1f}s")

concurrent_queries(5)
```

---

## Integration with Different Clients

### **Integration 1: Python Script**

```python
#!/usr/bin/env python3
"""HR Chatbot API Client"""

import requests
import json
from typing import Dict, Optional

class HRChatbotClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def upload_document(self, file_path: str) -> Optional[Dict]:
        """Upload HR document."""
        try:
            with open(file_path, "rb") as f:
                response = requests.post(
                    f"{self.base_url}/upload",
                    files={"file": f}
                )
            return response.json() if response.status_code == 200 else None
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    def ask_question(self, question: str) -> Optional[Dict]:
        """Ask a question."""
        try:
            response = requests.post(
                f"{self.base_url}/query",
                json={"query": question},
                timeout=60
            )
            return response.json() if response.status_code == 200 else None
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    def get_status(self) -> Optional[Dict]:
        """Get KB status."""
        try:
            response = requests.get(f"{self.base_url}/status")
            return response.json() if response.status_code == 200 else None
        except Exception as e:
            print(f"Error: {e}")
            return None

# Usage
if __name__ == "__main__":
    client = HRChatbotClient()
    
    # Upload
    result = client.upload_document("HR_Policy.pdf")
    if result and result["success"]:
        print(f"✓ Uploaded {result['chunks_created']} chunks")
    
    # Query
    answer = client.ask_question("How many leaves?")
    if answer:
        print(f"Answer: {answer['answer']}")
    
    # Status
    status = client.get_status()
    if status:
        print(f"KB ready: {status['ready']}")
```

---

### **Integration 2: JavaScript/Node.js**

```javascript
// hr-chatbot-client.js

const API_BASE_URL = "http://localhost:8000";

async function uploadDocument(file) {
  const formData = new FormData();
  formData.append("file", file);
  
  const response = await fetch(`${API_BASE_URL}/upload`, {
    method: "POST",
    body: formData
  });
  
  return await response.json();
}

async function askQuestion(question) {
  const response = await fetch(`${API_BASE_URL}/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query: question })
  });
  
  return await response.json();
}

async function getStatus() {
  const response = await fetch(`${API_BASE_URL}/status`);
  return await response.json();
}

// Usage
async function main() {
  // Check status
  const status = await getStatus();
  console.log("KB Ready:", status.ready);
  
  // Ask question
  const answer = await askQuestion("How many leaves do I get?");
  console.log("Answer:", answer.answer);
  console.log("Confidence:", answer.confidence);
}

main();
```

---

### **Integration 3: Shell Script**

```bash
#!/bin/bash
# hr-chatbot.sh

API="http://localhost:8000"

# Check status
status() {
    curl -s "$API/status" | jq .
}

# Upload file
upload() {
    if [ -z "$1" ]; then
        echo "Usage: $0 upload <file>"
        return 1
    fi
    
    curl -s -X POST \
        -F "file=@$1" \
        "$API/upload" | jq .
}

# Ask question
ask() {
    if [ -z "$1" ]; then
        echo "Usage: $0 ask '<question>'"
        return 1
    fi
    
    curl -s -X POST \
        -H "Content-Type: application/json" \
        -d "{\"query\": \"$1\"}" \
        "$API/query" | jq .
}

# Main
case "${1:-help}" in
    status)
        status
        ;;
    upload)
        upload "$2"
        ;;
    ask)
        ask "$2"
        ;;
    *)
        echo "HR Chatbot CLI"
        echo "Usage: $0 {status|upload|ask}"
        ;;
esac
```

**Usage:**
```bash
chmod +x hr-chatbot.sh

./hr-chatbot.sh status
./hr-chatbot.sh upload HR_Policy.pdf
./hr-chatbot.sh ask "How many leaves?"
```

---

## Summary

You now understand:

✅ All 6 endpoints and their purposes
✅ How to use each endpoint with real examples
✅ Error scenarios and how to handle them
✅ Performance characteristics
✅ Integration with different clients

**Next Step:** Try these examples yourself using cURL, Python, or JavaScript!
