"""
COMPONENT 6: Retriever
======================
Performs semantic search to find relevant document chunks.

THEORY CONNECTION: Part 3 & 4 - Retrieval & Semantic Search
- Embed user query using SAME model as documents
- Query vector database for K nearest neighbors
- Apply threshold: ignore low-relevance results
- Rank by similarity score

RETRIEVAL PROCESS (from theory Workflow B):
1. Question: "How many annual leaves?"
2. Embed question → 384-dim vector
3. Search vector DB
4. Get top-K (e.g., 5) chunks with scores
5. Filter by threshold (e.g., 0.5 similarity)
6. Return ranked results with metadata

KEY CONCEPT: Retrieval quality directly affects answer quality.
Good retrieval = good grounding = good answers
"""

import logging
from typing import List, Dict, Any, Tuple
import numpy as np

logger = logging.getLogger(__name__)


class Retriever:
    """
    Retrieves relevant document chunks for a query.

    Parameters:
    - k: Number of chunks to retrieve
    - threshold: Minimum similarity score
    - filter_low_relevance: Skip chunks below threshold
    """

    def __init__(
        self,
        vector_store,  # VectorStore instance
        embeddings_model,  # EmbeddingModel instance
        k: int = 5,
        similarity_threshold: float = 0.5
    ):
        """
        Initialize retriever.

        Args:
            vector_store: VectorStore instance
            embeddings_model: EmbeddingModel instance
            k: Default number of chunks to retrieve
            similarity_threshold: Minimum relevance score
        """
        self.vector_store = vector_store
        self.embeddings_model = embeddings_model
        self.k = k
        self.similarity_threshold = similarity_threshold

        logger.info(
            f"Retriever initialized: "
            f"k={k}, threshold={similarity_threshold}"
        )

    def retrieve(
        self,
        query: str,
        k: int = None,
        threshold: float = None
    ) -> Dict[str, Any]:
        """
        Retrieve relevant chunks for a query.

        THEORY: "Retriever receives query, searches DB, ranks results"

        Args:
            query: User's question
            k: Override default number of results
            threshold: Override default threshold

        Returns:
            {
                "query": "original query",
                "chunks": [
                    {
                        "id": "chunk_1",
                        "text": "...",
                        "similarity": 0.92,
                        "rank": 1,
                        "metadata": {...},
                        "above_threshold": true
                    },
                    ...
                ],
                "total_retrieved": 5,
                "above_threshold": 3,  # Chunks with similarity >= threshold
                "best_match_score": 0.92,
                "below_threshold_chunks": [...]  # For debugging
            }
        """
        k = k or self.k
        threshold = threshold if threshold is not None else self.similarity_threshold

        logger.info(f"Retrieving for query: '{query}'")
        logger.debug(f"Parameters: k={k}, threshold={threshold}")

        # Step 1: Embed the query
        # THEORY: "Question is converted to embedding" step
        query_embedding = self.embeddings_model.embed_text(query)
        logger.debug(f"Query embedded to {len(query_embedding)} dimensions")

        # Step 2: Search vector database
        # THEORY: "Vector DB search" - find similar chunks
        raw_results = self.vector_store.search(
            query_embedding=query_embedding,
            k=k
        )

        logger.info(f"Vector DB returned {len(raw_results)} results")

        # Step 3: Process and rank results
        # THEORY: "Rank by similarity" step
        processed_chunks = []

        for rank, result in enumerate(raw_results, 1):
            similarity = result['similarity']
            above_threshold = similarity >= threshold

            chunk = {
                "id": result['id'],
                "text": result['text'],
                "similarity": round(similarity, 3),
                "rank": rank,
                "metadata": result['metadata'],
                "above_threshold": above_threshold
            }

            processed_chunks.append(chunk)

            log_level = "✓" if above_threshold else "✗"
            logger.debug(
                f"{log_level} Rank {rank}: {similarity:.3f} - "
                f"{result['text'][:50]}..."
            )

        # Step 4: Separate high and low confidence
        # THEORY: "Filter by threshold" step
        above_threshold_chunks = [
            c for c in processed_chunks if c['above_threshold']
        ]
        below_threshold_chunks = [
            c for c in processed_chunks if not c['above_threshold']
        ]

        result = {
            "query": query,
            "chunks": above_threshold_chunks,  # Return above-threshold
            "total_retrieved": len(processed_chunks),
            "above_threshold_count": len(above_threshold_chunks),
            "best_match_score": max(
                [c['similarity'] for c in processed_chunks],
                default=0
            ),
            "below_threshold_chunks": below_threshold_chunks,  # For debugging
            "confidence": self._calculate_retrieval_confidence(
                above_threshold_chunks
            )
        }

        logger.info(
            f"✓ Retrieved {len(above_threshold_chunks)} "
            f"above-threshold chunks "
            f"(best score: {result['best_match_score']:.3f})"
        )

        return result

    def _calculate_retrieval_confidence(self, chunks: List[Dict]) -> float:
        """
        Calculate overall confidence in retrieval quality.

        THEORY: "Hallucination prevention" - if retrieval is poor,
        confidence should be low, and chatbot should refuse to answer.

        Args:
            chunks: Retrieved chunks above threshold

        Returns:
            Confidence score (0-1)
        """
        if not chunks:
            return 0.0

        # Calculate based on:
        # 1. Number of relevant chunks
        # 2. Best match quality

        num_chunks_factor = min(len(chunks) / 3, 1.0)  # Ideal: 3+ chunks
        best_score_factor = max([c['similarity'] for c in chunks])

        confidence = (num_chunks_factor + best_score_factor) / 2

        return round(confidence, 3)


"""
COMPONENT 7: Context Builder
=============================
Combines retrieved chunks into coherent context.

THEORY CONNECTION: Part 3 - Context Building
- Order chunks by relevance
- Format for LLM clarity
- Track token count
- Maintain source metadata
- Truncate if necessary

CONTEXT ASSEMBLY:
1. Take top-K chunks
2. Format with markers
3. Count tokens
4. If exceeds limit, truncate lower-scoring chunks
5. Build final context string
"""


class ContextBuilder:
    """
    Builds context from retrieved chunks.

    Responsibilities:
    - Combine chunks coherently
    - Add source attribution
    - Manage token count
    - Maintain metadata
    """

    def __init__(self, max_tokens: int = 1000):
        """
        Initialize context builder.

        Args:
            max_tokens: Maximum tokens in context (rough limit)
        """
        self.max_tokens = max_tokens
        logger.info(f"ContextBuilder initialized: max_tokens={max_tokens}")

    def build(self, retrieval_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build context from retrieved chunks.

        THEORY: "Context builder prepares retrieved content"

        Args:
            retrieval_result: Output from Retriever

        Returns:
            {
                "context": "formatted context string",
                "chunks_used": [chunk list],
                "token_estimate": 234,
                "truncated": false,
                "source_references": [...]
            }
        """
        chunks = retrieval_result.get('chunks', [])

        logger.info(f"Building context from {len(chunks)} chunks")

        if not chunks:
            logger.warning("No chunks to build context from")
            return {
                "context": "[No relevant information found]",
                "chunks_used": [],
                "token_estimate": 0,
                "truncated": False,
                "source_references": [],
                "confidence_note": "No relevant documents retrieved"
            }

        # Step 1: Format context
        # THEORY: "Format for LLM clarity" with markers and structure
        context_lines = ["---COMPANY KNOWLEDGE BASE---\n"]

        for chunk in chunks:
            # Add chunk with source marker
            context_lines.append(
                f"[From {chunk['metadata'].get('document', 'Unknown Document')} "
                f"- Relevance: {int(chunk['similarity']*100)}%]"
            )
            context_lines.append(chunk['text'])
            context_lines.append("")  # Blank line between chunks

        context_lines.append("---END KNOWLEDGE BASE---")

        # Step 2: Estimate tokens (rough: 1 token ≈ 4 chars)
        # THEORY: "Calculate token count" for LLM context window management
        full_context = "\n".join(context_lines)
        estimated_tokens = len(full_context) // 4

        # Step 3: Check if needs truncation
        # THEORY: "If exceeds limit, truncate lower-scoring chunks"
        truncated = False
        final_context = full_context

        if estimated_tokens > self.max_tokens:
            logger.warning(
                f"Context exceeds token limit "
                f"({estimated_tokens} > {self.max_tokens}). "
                f"Truncating..."
            )

            # Rebuild with fewer chunks
            context_lines = ["---COMPANY KNOWLEDGE BASE---\n"]
            token_count = 0
            chunks_used = []

            for chunk in chunks:
                chunk_text = f"{chunk['text']}\n"
                chunk_tokens = len(chunk_text) // 4

                if token_count + chunk_tokens <= self.max_tokens:
                    context_lines.append(
                        f"[From {chunk['metadata'].get('document', 'Unknown')} "
                        f"- Relevance: {int(chunk['similarity']*100)}%]"
                    )
                    context_lines.append(chunk['text'])
                    context_lines.append("")
                    token_count += chunk_tokens
                    chunks_used.append(chunk)
                else:
                    truncated = True
                    logger.info(
                        f"Truncated at {len(chunks_used)} chunks "
                        f"({token_count} tokens)"
                    )
                    break

            context_lines.append("---END KNOWLEDGE BASE---")
            final_context = "\n".join(context_lines)
            chunks = chunks_used

        # Step 4: Extract source references
        # THEORY: "Maintain source metadata" for attribution
        source_references = [
            {
                "document": chunk['metadata'].get('document', 'Unknown'),
                "page": chunk['metadata'].get('page', 'N/A'),
                "section": chunk['metadata'].get('section', 'N/A'),
                "relevance": chunk['similarity'],
                "text_snippet": chunk['text'][:200]
            }
            for chunk in chunks
        ]

        result = {
            "context": final_context,
            "chunks_used": chunks,
            "token_estimate": estimated_tokens if not truncated else len(final_context) // 4,
            "truncated": truncated,
            "source_references": source_references
        }

        logger.info(
            f"✓ Context built: "
            f"{len(chunks)} chunks, "
            f"~{result['token_estimate']} tokens"
        )

        return result


# ==============================================================================
# DEMONSTRATION
# ==============================================================================

def demo_retriever_and_context_builder():
    """
    Demonstrates retrieval and context building.
    """

    print("\n" + "="*70)
    print("COMPONENTS 6 & 7: RETRIEVER & CONTEXT BUILDER - DEMONSTRATION")
    print("="*70)

    # This would run if we had embeddings and vector store initialized
    print("\nNote: Full demo requires VectorStore with documents")
    print("This component will be tested in the integrated pipeline")


if __name__ == "__main__":
    demo_retriever_and_context_builder()
