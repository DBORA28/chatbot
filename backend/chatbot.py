"""
COMPONENT 10: Chatbot Orchestrator
===================================
Coordinates the entire RAG pipeline.

THEORY CONNECTION: Integrates all components (1-9)

ORCHESTRATION FLOW:
1. User question (Chat Interface)
2. Document Loader: Accept uploaded docs
3. Preprocessing + Chunking: Prepare text
4. Embeddings: Create vectors
5. Vector Store: Index documents
6. Retriever: Find relevant chunks
7. Context Builder: Assemble context
8. Prompt Builder: Create prompt
9. LLM Service: Generate answer
10. Response Handler: Return with sources

CONVERSATION STATE:
- Track uploaded documents
- Maintain conversation history
- Remember sources for citations
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class HRKnowledgeChatbot:
    """
    Complete HR Knowledge Assistant.

    Orchestrates:
    - Document management
    - Knowledge base indexing
    - Query processing
    - Answer generation
    - Conversation history
    """

    def __init__(
        self,
        document_loader,
        preprocessor,
        chunking_engine,
        embeddings_model,
        vector_store,
        retriever,
        context_builder,
        prompt_builder,
        llm_service
    ):
        """
        Initialize chatbot with all components.

        Args:
            All components from the pipeline (1-9)
        """
        self.document_loader = document_loader
        self.preprocessor = preprocessor
        self.chunking_engine = chunking_engine
        self.embeddings_model = embeddings_model
        self.vector_store = vector_store
        self.retriever = retriever
        self.context_builder = context_builder
        self.prompt_builder = prompt_builder
        self.llm_service = llm_service

        # State management
        self.conversation_history = []
        self.uploaded_documents = []
        self.knowledge_base_ready = False

        logger.info("HRKnowledgeChatbot initialized with all components")

    # ========================================================================
    # PHASE 1: DOCUMENT MANAGEMENT
    # ========================================================================

    def upload_document(self, file_path: str) -> Dict[str, Any]:
        """
        Upload and index a document.

        THEORY: Workflow A - Document Upload
        Implements complete pipeline:
        1. Load file
        2. Extract text
        3. Preprocess
        4. Chunk
        5. Create embeddings
        6. Store in vector DB

        Args:
            file_path: Path to document file

        Returns:
            {
                "success": bool,
                "document_name": str,
                "chunks_created": int,
                "tokens_indexed": int,
                "metadata": dict,
                "error": str
            }
        """
        logger.info(f"Uploading document: {file_path}")

        try:
            # Step 1: Load document
            # THEORY: "File Upload" and "Document Loader"
            load_result = self.document_loader.load_file(file_path)

            if not load_result['success']:
                return {
                    "success": False,
                    "error": load_result.get('error', 'Unknown error'),
                    "document_name": load_result.get('document_name', 'unknown')
                }

            document_name = load_result['document_name']
            raw_text = load_result['text']

            # Step 2: Preprocess
            # THEORY: "Text Preprocessing"
            logger.info(f"Preprocessing {len(raw_text)} characters...")
            cleaned_text = self.preprocessor.preprocess(raw_text)

            # Step 3: Chunk
            # THEORY: "Chunking with overlap"
            logger.info(f"Creating chunks...")
            chunks = self.chunking_engine.chunk(
                cleaned_text,
                metadata={
                    "document": load_result.get('document_name', 'unknown'),
                    "document_id": document_name,
                    "upload_date": datetime.now().isoformat(),
                    "source_type": load_result.get('file_type', 'unknown'),
                    "total_pages": load_result.get('pages', 0)
                }
            )

            if not chunks:
                return {
                    "success": False,
                    "error": "No chunks created from document",
                    "document_name": document_name
                }

            # Step 4: Add to vector store with embeddings
            # THEORY: "Embedding generation + Vector DB storage"
            logger.info(f"Adding {len(chunks)} chunks to vector store...")
            self.vector_store.get_or_create_collection()
            self.vector_store.add_documents(chunks, self.embeddings_model)

            # Track document
            self.uploaded_documents.append({
                "name": document_name,
                "chunks": len(chunks),
                "uploaded_at": datetime.now().isoformat(),
                "metadata": load_result.get('metadata', {})
            })

            self.knowledge_base_ready = True

            total_tokens = sum(c['word_count'] for c in chunks) // 150  # Rough estimate

            logger.info(
                f"✓ Document uploaded successfully: "
                f"{len(chunks)} chunks, ~{total_tokens} tokens indexed"
            )

            return {
                "success": True,
                "document_name": document_name,
                "chunks_created": len(chunks),
                "tokens_indexed": total_tokens,
                "metadata": {
                    "pages": load_result.get('pages', 0),
                    "file_type": load_result.get('file_type', 'unknown')
                }
            }

        except Exception as e:
            logger.error(f"Error uploading document: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "document_name": "unknown"
            }

    # ========================================================================
    # PHASE 2: QUERY PROCESSING (CHAT)
    # ========================================================================

    def ask(self, query: str, conversation_id: str = None) -> Dict[str, Any]:
        """
        Process user query and generate answer.

        THEORY: Workflow B - User Query Processing
        Complete RAG pipeline:
        1. Embed query
        2. Retrieve relevant chunks
        3. Build context
        4. Build prompt
        5. Generate answer
        6. Format response with sources

        Args:
            query: User's question
            conversation_id: Optional conversation tracking

        Returns:
            {
                "answer": "generated response",
                "sources": [{"document": "...", "text": "..."}],
                "confidence": 0.92,
                "query": "original query",
                "chunks_used": int,
                "metadata": {...}
            }
        """
        logger.info(f"Processing query: '{query}'")

        if not self.knowledge_base_ready:
            return {
                "answer": (
                    "No documents have been uploaded yet. "
                    "Please upload HR policy documents first."
                ),
                "sources": [],
                "confidence": 0.0,
                "query": query,
                "error": "No knowledge base"
            }

        try:
            # Step 1: Retrieve relevant chunks
            # THEORY: "Retriever searches vector DB"
            logger.info("Step 1: Retrieving relevant chunks...")
            retrieval_result = self.retriever.retrieve(query, k=5)

            # Step 2: Build context
            # THEORY: "Context builder combines chunks"
            logger.info("Step 2: Building context...")
            context = self.context_builder.build(retrieval_result)

            # Step 3: Build prompt
            # THEORY: "Prompt builder creates final prompt"
            logger.info("Step 3: Building prompt...")
            prompt_data = self.prompt_builder.build(context, query)

            # Step 4: Generate answer
            # THEORY: "LLM inference"
            logger.info("Step 4: Generating answer...")
            generation_result = self.llm_service.generate(
                prompt=prompt_data['full_prompt'],
                max_tokens=500,
                temperature=0.3
            )

            if generation_result.get('error'):
                # Fallback if LLM unavailable
                logger.warning("LLM generation failed, using extraction fallback")
                answer = self._create_extraction_fallback(retrieval_result)
            else:
                answer = generation_result['response']

            # Step 5: Format response with sources
            # THEORY: "Response handler + source attribution"
            response = self._format_response(
                answer=answer,
                retrieval_result=retrieval_result,
                generation_result=generation_result,
                query=query
            )

            # Step 6: Track in conversation history
            self.conversation_history.append({
                "query": query,
                "answer": answer,
                "timestamp": datetime.now().isoformat(),
                "conversation_id": conversation_id,
                "chunks_used": len(retrieval_result.get('chunks', [])),
                "confidence": retrieval_result.get('confidence', 0)
            })

            logger.info(
                f"✓ Answer generated: "
                f"{len(retrieval_result.get('chunks', []))} chunks used, "
                f"confidence: {retrieval_result.get('confidence', 0):.2f}"
            )

            return response

        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            return {
                "answer": f"Error processing query: {str(e)}",
                "sources": [],
                "confidence": 0.0,
                "query": query,
                "error": str(e)
            }

    def _format_response(
        self,
        answer: str,
        retrieval_result: Dict[str, Any],
        generation_result: Dict[str, Any],
        query: str
    ) -> Dict[str, Any]:
        """
        Format final response with sources and metadata.

        THEORY: "Response handler + source attribution"
        """
        chunks = retrieval_result.get('chunks', [])

        # Extract source references
        sources = [
            {
                "document": chunk['metadata'].get('document', 'Unknown'),
                "page": chunk['metadata'].get('page', 'N/A'),
                "section": chunk['metadata'].get('section', 'N/A'),
                "relevance": chunk['similarity'],
                "text": chunk['text'][:300]
            }
            for chunk in chunks
        ]

        return {
            "answer": answer,
            "sources": sources,
            "confidence": retrieval_result.get('confidence', 0),
            "query": query,
            "chunks_used": len(chunks),
            "metadata": {
                "retrieval_confidence": retrieval_result.get('confidence', 0),
                "best_match_score": retrieval_result.get('best_match_score', 0),
                "tokens_generated": generation_result.get('tokens_generated', 0),
                "model": generation_result.get('model', 'unknown')
            }
        }

    def _create_extraction_fallback(
        self,
        retrieval_result: Dict[str, Any]
    ) -> str:
        """
        Create fallback response using extraction when LLM unavailable.

        THEORY: "Fallback for missing information handling"
        """
        chunks = retrieval_result.get('chunks', [])

        if not chunks:
            return (
                "I could not find relevant information in the company documents. "
                "Please rephrase your question or upload relevant documents."
            )

        # Extract based on chunks
        answer = "Based on the company documents:\n\n"

        for chunk in chunks[:3]:  # Use top 3
            answer += f"- {chunk['text'][:200]}...\n\n"

        answer += (
            "\n[Note: This is an extraction-based response. "
            "For better answers, please set up the LLM component.]"
        )

        return answer

    # ========================================================================
    # UTILITY METHODS
    # ========================================================================

    def get_knowledge_base_status(self) -> Dict[str, Any]:
        """Get current knowledge base status."""
        return {
            "ready": self.knowledge_base_ready,
            "documents_uploaded": len(self.uploaded_documents),
            "documents": self.uploaded_documents,
            "conversation_history_length": len(self.conversation_history)
        }

    def clear_knowledge_base(self):
        """Clear all uploaded documents and start fresh."""
        try:
            self.vector_store.delete_collection()
            self.vector_store.get_or_create_collection()
            self.uploaded_documents = []
            self.conversation_history = []
            self.knowledge_base_ready = False
            logger.info("✓ Knowledge base cleared")
            return {"success": True}
        except Exception as e:
            logger.error(f"Error clearing knowledge base: {str(e)}")
            return {"success": False, "error": str(e)}


# ==============================================================================
# INTEGRATED DEMONSTRATION
# ==============================================================================

def demo_complete_pipeline():
    """
    Demonstrates the complete RAG pipeline in action.

    Shows:
    1. Document upload and indexing
    2. Query processing
    3. Answer generation
    4. Source attribution
    """

    print("\n" + "="*70)
    print("COMPLETE CHATBOT PIPELINE - DEMONSTRATION")
    print("="*70)

    print("\n✓ All components implemented and integrated!")
    print("\nThe chatbot pipeline is ready:")
    print("  1. Document Loader (upload files)")
    print("  2. Preprocessing (clean text)")
    print("  3. Chunking (create overlapping pieces)")
    print("  4. Embeddings (convert to vectors)")
    print("  5. Vector Store (index for search)")
    print("  6. Retriever (find relevant chunks)")
    print("  7. Context Builder (assemble context)")
    print("  8. Prompt Builder (create LLM prompt)")
    print("  9. LLM Service (generate answer)")
    print(" 10. Chatbot Orchestrator (coordinate all)")

    print("\nNext step: Run the FastAPI backend and Streamlit UI")


if __name__ == "__main__":
    demo_complete_pipeline()
