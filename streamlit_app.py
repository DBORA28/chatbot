"""
Streamlit Frontend for HR Knowledge Chatbot

User interface for:
- Uploading HR policy documents
- Asking questions
- Viewing answers with sources
- Managing knowledge base

Run with: streamlit run streamlit_app.py
"""

import streamlit as st
import requests
import json
from typing import Dict, Any, List
import time

# ==============================================================================
# CONFIGURATION
# ==============================================================================

API_BASE_URL = "http://localhost:8000"

st.set_page_config(
    page_title="HR Knowledge Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# CUSTOM STYLING
# ==============================================================================

st.markdown("""
<style>
    .main {
        padding-top: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2em;
    }
    .source-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .confidence-high {
        color: #28a745;
    }
    .confidence-low {
        color: #dc3545;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# SESSION STATE INITIALIZATION
# ==============================================================================

if "conversation" not in st.session_state:
    st.session_state.conversation = []

if "knowledge_base_status" not in st.session_state:
    st.session_state.knowledge_base_status = None

if "api_available" not in st.session_state:
    st.session_state.api_available = False


# ==============================================================================
# UTILITY FUNCTIONS
# ==============================================================================

def check_api_availability():
    """Check if FastAPI backend is available."""
    try:
        response = requests.get(f"{API_BASE_URL}/", timeout=2)
        return response.status_code == 200
    except:
        return False


def get_knowledge_base_status():
    """Fetch knowledge base status from API."""
    try:
        response = requests.get(f"{API_BASE_URL}/status", timeout=5)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None


def upload_file_to_api(file_data: bytes, filename: str) -> Dict[str, Any]:
    """Upload a file to the backend API."""
    try:
        files = {"file": (filename, file_data)}
        response = requests.post(
            f"{API_BASE_URL}/upload",
            files=files,
            timeout=30
        )

        if response.status_code == 200:
            return response.json()
        else:
            return {"success": False, "error": f"Server error: {response.status_code}"}

    except requests.exceptions.Timeout:
        return {"success": False, "error": "Request timeout. File may be too large."}
    except Exception as e:
        return {"success": False, "error": str(e)}


def query_chatbot(question: str) -> Dict[str, Any]:
    """Send a query to the chatbot."""
    try:
        payload = {
            "query": question,
            "conversation_id": "web_ui"
        }

        response = requests.post(
            f"{API_BASE_URL}/query",
            json=payload,
            timeout=60
        )

        if response.status_code == 200:
            return response.json()
        else:
            return {
                "answer": f"Error from server: {response.status_code}",
                "sources": [],
                "confidence": 0,
                "query": question,
                "chunks_used": 0,
                "metadata": {}
            }

    except requests.exceptions.Timeout:
        return {
            "answer": "Request timeout. The LLM is taking too long to generate a response.",
            "sources": [],
            "confidence": 0,
            "query": question,
            "chunks_used": 0,
            "metadata": {}
        }
    except Exception as e:
        return {
            "answer": f"Error: {str(e)}",
            "sources": [],
            "confidence": 0,
            "query": question,
            "chunks_used": 0,
            "metadata": {}
        }


def clear_knowledge_base():
    """Clear all uploaded documents."""
    try:
        response = requests.post(f"{API_BASE_URL}/clear", timeout=10)
        return response.status_code == 200
    except:
        return False


# ==============================================================================
# PAGE HEADER
# ==============================================================================

st.title("🤖 HR Knowledge Chatbot")
st.markdown(
    "An AI-powered assistant that answers HR policy questions "
    "based on uploaded company documents."
)

# Check API availability
st.session_state.api_available = check_api_availability()

if not st.session_state.api_available:
    st.error(
        "⚠️ **Backend API is not available**\n\n"
        "Make sure the FastAPI server is running:\n"
        "```bash\nuvicorn app:app --reload --port 8000\n```"
    )
    st.stop()

st.success("✓ Backend API is connected")

# ==============================================================================
# MAIN INTERFACE TABS
# ==============================================================================

tab1, tab2, tab3 = st.tabs([
    "💬 Chat",
    "📄 Document Management",
    "ℹ️ About"
])

# ==============================================================================
# TAB 1: CHAT INTERFACE
# ==============================================================================

with tab1:
    # Get current status
    status = get_knowledge_base_status()

    if status and status["ready"]:
        # Knowledge base is ready
        st.success(f"✓ Knowledge Base Ready ({status['documents_uploaded']} documents)")

        # Display conversation history
        st.subheader("Conversation History")

        conversation_container = st.container()

        # Chat input
        st.divider()
        st.subheader("Ask a Question")

        col1, col2 = st.columns([6, 1])

        with col1:
            user_question = st.text_input(
                "Your question:",
                placeholder="e.g., How many annual leaves do I get?",
                key="question_input"
            )

        with col2:
            send_button = st.button("Send 📤", use_container_width=True)

        # Process question
        if send_button and user_question:
            with st.spinner("Processing your question..."):
                response = query_chatbot(user_question)

            # Add to conversation history
            st.session_state.conversation.append({
                "role": "user",
                "content": user_question
            })
            st.session_state.conversation.append({
                "role": "assistant",
                "content": response
            })

            st.rerun()

        # Display conversation
        with conversation_container:
            for message in st.session_state.conversation:
                if message["role"] == "user":
                    st.chat_message("user").write(message["content"])

                else:  # assistant
                    with st.chat_message("assistant"):
                        response = message["content"]

                        # Display answer
                        st.write(response["answer"])

                        # Display metadata
                        col1, col2, col3 = st.columns(3)

                        with col1:
                            confidence = response["confidence"]
                            confidence_color = "confidence-high" if confidence > 0.6 else "confidence-low"
                            st.markdown(
                                f"<div class='{confidence_color}'>"
                                f"**Confidence:** {confidence:.0%}</div>",
                                unsafe_allow_html=True
                            )

                        with col2:
                            st.markdown(f"**Chunks Used:** {response['chunks_used']}")

                        with col3:
                            st.markdown(
                                f"**Model:** {response['metadata'].get('model', 'Unknown')}"
                            )

                        # Display sources
                        if response["sources"]:
                            st.subheader("📚 Sources")

                            for i, source in enumerate(response["sources"], 1):
                                with st.expander(
                                    f"Source {i}: {source['document']} "
                                    f"(Relevance: {int(source['relevance']*100)}%)"
                                ):
                                    st.markdown(f"**Section:** {source['section']}")
                                    st.markdown(f"**Relevance:** {source['relevance']:.2%}")
                                    st.info(source['text'])

                        st.divider()

    else:
        # Knowledge base not ready
        st.warning(
            "📚 **No documents uploaded yet**\n\n"
            "Please upload HR policy documents in the 'Document Management' tab "
            "before asking questions."
        )


# ==============================================================================
# TAB 2: DOCUMENT MANAGEMENT
# ==============================================================================

with tab2:
    st.subheader("📄 Upload Documents")

    st.info(
        "Upload HR policy documents (PDF, DOCX, or TXT) to build the knowledge base. "
        "Documents will be automatically processed and indexed for retrieval."
    )

    # Upload section
    uploaded_file = st.file_uploader(
        "Choose a file to upload",
        type=["pdf", "docx", "txt"],
        help="Supported formats: PDF, DOCX, TXT"
    )

    if uploaded_file is not None:
        col1, col2 = st.columns([4, 1])

        with col1:
            st.write(f"**Selected file:** {uploaded_file.name}")

        with col2:
            upload_button = st.button("Upload 📤", use_container_width=True)

        if upload_button:
            with st.spinner(f"Processing {uploaded_file.name}..."):
                # Read file
                file_data = uploaded_file.read()

                # Upload to API
                result = upload_file_to_api(file_data, uploaded_file.name)

            if result.get("success"):
                st.success(
                    f"✓ **Document uploaded successfully!**\n\n"
                    f"- Document: {result['document_name']}\n"
                    f"- Chunks created: {result['chunks_created']}\n"
                    f"- Tokens indexed: {result['tokens_indexed']}\n"
                    f"- Pages: {result['metadata'].get('pages', 'N/A')}"
                )
                time.sleep(2)
                st.rerun()
            else:
                st.error(f"❌ Upload failed: {result.get('error', 'Unknown error')}")

    # Knowledge Base Status
    st.divider()
    st.subheader("📊 Knowledge Base Status")

    status = get_knowledge_base_status()

    if status:
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Status", "Ready ✓" if status["ready"] else "Empty")

        with col2:
            st.metric("Documents Uploaded", status["documents_uploaded"])

        with col3:
            st.metric("Queries Processed", status["conversation_history_length"])

        # List uploaded documents
        if status["documents"]:
            st.subheader("Uploaded Documents")

            for doc in status["documents"]:
                with st.expander(f"📄 {doc['name']}"):
                    st.write(f"**Chunks:** {doc['chunks']}")
                    st.write(f"**Uploaded:** {doc['uploaded_at']}")
                    st.write(f"**Type:** {doc['metadata'].get('source_type', 'Unknown')}")

        # Clear knowledge base
        st.divider()

        if st.button("🗑️ Clear Knowledge Base", help="Delete all uploaded documents"):
            with st.spinner("Clearing knowledge base..."):
                success = clear_knowledge_base()

            if success:
                st.success("✓ Knowledge base cleared")
                st.session_state.conversation = []
                time.sleep(2)
                st.rerun()
            else:
                st.error("Failed to clear knowledge base")


# ==============================================================================
# TAB 3: ABOUT & DOCUMENTATION
# ==============================================================================

with tab3:
    st.subheader("About This Chatbot")

    st.markdown("""
    ### How It Works

    This chatbot uses **Retrieval-Augmented Generation (RAG)** to answer HR policy questions
    based on uploaded documents.

    **Pipeline Steps:**

    1. **Document Upload** - Upload HR policy documents (PDF, DOCX, or TXT)
    2. **Text Extraction** - Extract text from documents
    3. **Preprocessing** - Clean and normalize the text
    4. **Chunking** - Split documents into small, meaningful pieces
    5. **Embedding** - Convert text chunks into numerical vectors (384-dimensional)
    6. **Vector Database** - Store chunks in ChromaDB for fast retrieval
    7. **Semantic Search** - Find relevant chunks for user questions
    8. **Context Assembly** - Combine top matching chunks
    9. **Prompt Engineering** - Structure the information for the LLM
    10. **Answer Generation** - Use Mistral-7B to generate grounded answers

    ### Key Features

    - 🔒 **Local & Private** - All processing happens on your machine
    - 📚 **Grounded Answers** - Responses are based only on uploaded documents
    - 📄 **Source Attribution** - See which documents answers came from
    - 💾 **Persistent KB** - Knowledge base saved between sessions
    - ⚡ **Fast Retrieval** - Semantic search finds relevant information quickly

    ### Components Used

    **Embedding Model:** Sentence-BERT (all-MiniLM-L6-v2)
    - 384-dimensional vectors
    - Semantic understanding
    - Fast on CPU

    **Vector Database:** ChromaDB
    - Local storage
    - Fast similarity search
    - Persistent collections

    **LLM:** Mistral-7B
    - 7 billion parameters
    - Runs locally via Ollama
    - Good instruction following

    **Backend:** FastAPI
    - RESTful API
    - Fast and modern
    - Interactive documentation

    **Frontend:** Streamlit
    - User-friendly interface
    - Real-time updates
    - Easy to extend

    ### Architecture Diagram

    ```
    User Question
         │
         ▼
    [Embedding Model] ──► Vector (384-dim)
         │                       │
         ▼                       ▼
    [Vector Database] ◄─── Similarity Search
         │
         ├─► Top-K Chunks
         │
         ▼
    [Context Builder]
         │
         ▼
    [Prompt Builder]
         │
         ▼
    [LLM Inference]
         │
         ▼
    Grounded Answer + Sources
    ```

    ### Troubleshooting

    **Q: Backend API not connecting**
    - Make sure FastAPI server is running: `uvicorn app:app --reload --port 8000`

    **Q: Answers seem generic/hallucinated**
    - Upload more comprehensive HR policy documents
    - Adjust retrieval threshold in backend configuration

    **Q: LLM is not generating answers**
    - Make sure Ollama is installed and running: `ollama serve`
    - Download Mistral model: `ollama pull mistral`

    **Q: Slow performance**
    - Embedding and retrieval should be fast (< 1 second)
    - LLM generation depends on hardware (CPU/GPU)
    - Use smaller chunks for faster retrieval

    ### Related Components (from ai-labs-base)

    This chatbot demonstrates RAG concepts used in ai-labs-base:
    - **Embedzilla:** Document processing & embeddings
    - **Knowledge Base:** Vector storage & retrieval
    - **Context Manager:** Context assembly
    - **Ghost Operators:** LLM orchestration
    - **Inference Service:** LLM inference
    """)


# ==============================================================================
# FOOTER
# ==============================================================================

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.write("**Backend:** FastAPI")

with col2:
    st.write("**Frontend:** Streamlit")

with col3:
    st.write("**LLM:** Mistral-7B")

st.write("---")
st.markdown(
    "<p style='text-align: center; color: gray;'>"
    "HR Knowledge Chatbot | RAG-Based Question Answering System"
    "</p>",
    unsafe_allow_html=True
)
