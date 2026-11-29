"""
COMPONENT 4: Embeddings
=======================
Converts text into numerical vectors (embeddings).

THEORY CONNECTION: Part 3 & 4 - Embeddings
- Text → 384-dimensional vector using SBERT
- Same model used for chunks AND queries
- Semantic similarity measured by cosine similarity
- Two semantically similar texts have similar vectors

WHY EMBEDDINGS WORK:
The embedding model (trained on billions of texts) learns that:
- "annual leaves" and "yearly leave allowance" are similar
- "leave policy" and "vacation policy" are related
- "medical certificate" and "doctor's note" are related

VECTOR SIMILARITY:
Similarity(v1, v2) = (v1 · v2) / (||v1|| × ||v2||)
Returns: -1 (opposite) to 1 (identical)
For RAG: We care about 0.5+ similarity (reasonably related)
"""

import logging
from typing import List, Dict, Any, Union
import numpy as np

logger = logging.getLogger(__name__)


class EmbeddingModel:
    """
    Wrapper around Sentence-BERT embedding model.

    Model: all-MiniLM-L6-v2
    - Dimensions: 384 (each embedding is 384 numbers)
    - Size: ~22MB (runs on CPU)
    - Quality: Good for general text
    - Speed: Fast on CPU

    THEORY: This is the actual "Embedding Model" component
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize embedding model.

        Args:
            model_name: HuggingFace model identifier
        """
        self.model_name = model_name
        self.model = None
        self.dimensions = None

        logger.info(f"Initializing embedding model: {model_name}")
        self._load_model()

    def _load_model(self):
        """Load the sentence-transformer model."""
        try:
            from sentence_transformers import SentenceTransformer

            # Load model from HuggingFace
            # First run will download the model (~22MB)
            self.model = SentenceTransformer(self.model_name)
            self.dimensions = self.model.get_sentence_embedding_dimension()

            logger.info(
                f"✓ Loaded embedding model '{self.model_name}' "
                f"({self.dimensions} dimensions)"
            )

        except ImportError:
            logger.error(
                "sentence-transformers not installed. "
                "Install with: pip install sentence-transformers"
            )
            raise

    def embed_text(self, text: str) -> np.ndarray:
        """
        Convert a single text to embedding vector.

        THEORY: "Create embedding" step

        Args:
            text: Text to embed

        Returns:
            numpy array of shape (384,) containing the embedding
        """
        if not text or not text.strip():
            # Return zero vector for empty text
            return np.zeros(self.dimensions)

        # Generate embedding
        # This is where the magic happens - the model converts text to vector
        embedding = self.model.encode(text, convert_to_numpy=True)

        return embedding

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        Convert multiple texts to embeddings (batch processing).

        Much faster than embed_text in a loop.

        Args:
            texts: List of texts to embed

        Returns:
            numpy array of shape (N, 384) where N is number of texts
        """
        # Remove empty texts but track positions
        non_empty_texts = [t for t in texts if t and t.strip()]

        if not non_empty_texts:
            return np.zeros((len(texts), self.dimensions))

        # Batch encode all texts at once
        embeddings = self.model.encode(
            non_empty_texts,
            convert_to_numpy=True,
            show_progress_bar=False
        )

        return embeddings

    @staticmethod
    def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two vectors.

        THEORY: "Similarity scores" - this is how we find relevant chunks

        Args:
            vec1: First embedding vector
            vec2: Second embedding vector

        Returns:
            Similarity score from -1 to 1
            (1 = identical, 0 = unrelated, -1 = opposite)
        """
        # Cosine similarity formula: (v1 · v2) / (||v1|| × ||v2||)

        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        dot_product = np.dot(vec1, vec2)
        similarity = dot_product / (norm1 * norm2)

        return float(similarity)


"""
COMPONENT 5: Vector Database
=============================
Stores embeddings and enables fast semantic search.

THEORY CONNECTION: Part 3 & 4 - Vector Database
- ChromaDB: Local vector database
- Stores: Original text, embedding vector, metadata
- Enables: Fast similarity search
- Uses: FAISS for indexing (behind the scenes)

VECTOR DATABASE SCHEMA:
{
  "id": "chunk_1",
  "text": "Full chunk text...",
  "embedding": [0.123, -0.456, ...],  # 384 numbers
  "metadata": {
    "document": "HR_Policy.pdf",
    "page": 3,
    "chunk_index": 5
  }
}
"""


class VectorStore:
    """
    Wrapper around ChromaDB for storing and retrieving embeddings.

    Handles:
    - Creating collections
    - Adding documents with embeddings
    - Semantic search
    - Metadata tracking
    """

    def __init__(
        self,
        collection_name: str = "hr_documents",
        persist_dir: str = "knowledge_base"
    ):
        """
        Initialize vector store.

        Args:
            collection_name: Name of the collection (like a table)
            persist_dir: Directory to save database
        """
        self.collection_name = collection_name
        self.persist_dir = persist_dir
        self.client = None
        self.collection = None

        logger.info(f"Initializing VectorStore: {collection_name}")
        self._initialize_db()

    def _initialize_db(self):
        """Initialize ChromaDB connection."""
        try:
            import chromadb

            # Create persistent client
            # This saves the database to disk
            self.client = chromadb.Client(
                chromadb.config.Settings(
                    chroma_db_impl="duckdb+parquet",
                    persist_directory=self.persist_dir,
                    anonymized_telemetry=False
                )
            )

            logger.info(f"✓ ChromaDB initialized at {self.persist_dir}")

        except ImportError:
            logger.error(
                "chromadb not installed. "
                "Install with: pip install chromadb"
            )
            raise

    def get_or_create_collection(self):
        """Get existing collection or create new one."""
        try:
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}  # Use cosine distance
            )

            count = self.collection.count()
            logger.info(
                f"✓ Collection '{self.collection_name}' ready "
                f"({count} documents)"
            )

            return self.collection

        except Exception as e:
            logger.error(f"Error creating/getting collection: {str(e)}")
            raise

    def add_documents(
        self,
        documents: List[Dict[str, Any]],
        embeddings_model: EmbeddingModel
    ) -> int:
        """
        Add documents with embeddings to the vector store.

        THEORY: "Vector database storage" step

        Args:
            documents: List of documents with 'text' and 'metadata'
            embeddings_model: EmbeddingModel instance

        Returns:
            Number of documents added
        """
        if not self.collection:
            self.get_or_create_collection()

        logger.info(f"Adding {len(documents)} documents to vector store...")

        # Extract texts for embedding
        texts = [doc['text'] for doc in documents]

        # Generate embeddings for all documents at once
        # THEORY: "Embedding generation" - convert chunks to vectors
        embeddings = embeddings_model.embed_texts(texts)

        # Prepare data for ChromaDB
        ids = []
        metadatas = []

        for i, doc in enumerate(documents):
            doc_id = doc.get('id', f"doc_{i}")
            ids.append(doc_id)
            metadatas.append(doc.get('metadata', {}))

        # Add to database
        try:
            self.collection.add(
                ids=ids,
                embeddings=embeddings.tolist(),  # Convert numpy to list
                documents=texts,
                metadatas=metadatas
            )

            logger.info(f"✓ Successfully added {len(documents)} documents")
            return len(documents)

        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            raise

    def search(
        self,
        query_text: str,
        query_embedding: np.ndarray = None,
        k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents.

        THEORY: "Vector database search" - retrieve top-K most similar chunks

        Args:
            query_text: Search query (or use query_embedding directly)
            query_embedding: Pre-computed query embedding (optional)
            k: Number of results to return

        Returns:
            List of results:
            [
                {
                    "id": "chunk_1",
                    "text": "matching text...",
                    "similarity": 0.92,
                    "metadata": {...}
                },
                ...
            ]
        """
        if not self.collection:
            logger.error("Collection not initialized. Call get_or_create_collection()")
            return []

        try:
            # Query the collection
            results = self.collection.query(
                query_embeddings=query_embedding.tolist() if query_embedding is not None else None,
                query_texts=query_text if query_embedding is None else None,
                n_results=k
            )

            # Format results
            formatted_results = []

            if results and results['ids'] and results['ids'][0]:
                for i, doc_id in enumerate(results['ids'][0]):
                    # ChromaDB returns distances, not similarities
                    # For cosine distance: similarity = 1 - distance
                    distance = results['distances'][0][i] if results['distances'] else 0
                    similarity = 1 - distance  # Convert distance to similarity

                    result = {
                        "id": doc_id,
                        "text": results['documents'][0][i] if results['documents'] else "",
                        "similarity": max(0, similarity),  # Clamp to 0-1
                        "metadata": results['metadatas'][0][i] if results['metadatas'] else {}
                    }

                    formatted_results.append(result)

            logger.debug(f"Query returned {len(formatted_results)} results")
            return formatted_results

        except Exception as e:
            logger.error(f"Error searching: {str(e)}")
            return []

    def delete_collection(self):
        """Delete the entire collection."""
        try:
            self.client.delete_collection(name=self.collection_name)
            logger.info(f"✓ Deleted collection '{self.collection_name}'")
        except Exception as e:
            logger.error(f"Error deleting collection: {str(e)}")


# ==============================================================================
# DEMONSTRATION
# ==============================================================================

def demo_embeddings_and_vector_store():
    """
    Demonstrates embeddings and vector store.

    Shows:
    1. Creating embeddings from text
    2. Storing in vector database
    3. Semantic search with similarity scores
    """

    print("\n" + "="*70)
    print("COMPONENTS 4 & 5: EMBEDDINGS & VECTOR STORE - DEMONSTRATION")
    print("="*70)

    # Initialize embedding model
    print("\n--- Step 1: Initialize Embedding Model ---")
    embeddings_model = EmbeddingModel(model_name="all-MiniLM-L6-v2")

    # Sample documents (chunks from previous step)
    documents = [
        {
            "id": "chunk_1",
            "text": "Employees are entitled to 20 annual leaves per fiscal year.",
            "metadata": {"document": "HR_Policy.pdf", "section": "Annual Leave"}
        },
        {
            "id": "chunk_2",
            "text": "Employees are entitled to 10 sick leaves per year.",
            "metadata": {"document": "HR_Policy.pdf", "section": "Sick Leave"}
        },
        {
            "id": "chunk_3",
            "text": "Manager approval required for leaves exceeding 5 consecutive days.",
            "metadata": {"document": "HR_Policy.pdf", "section": "Approval Process"}
        },
        {
            "id": "chunk_4",
            "text": "Employees can work from home twice per week with manager approval.",
            "metadata": {"document": "HR_Policy.pdf", "section": "Work From Home"}
        }
    ]

    # Step 1: Create embeddings
    print("\n--- Step 2: Create Embeddings for Documents ---")
    texts = [doc['text'] for doc in documents]
    embeddings = embeddings_model.embed_texts(texts)

    print(f"Created embeddings: {embeddings.shape[0]} documents, {embeddings.shape[1]} dimensions")
    print(f"\nSample embedding (first 10 of 384 values):")
    print(f"  {embeddings[0][:10]}")
    print(f"  (each document has 384 numbers representing its meaning)")

    # Step 2: Store in vector database
    print("\n--- Step 3: Store in Vector Database (ChromaDB) ---")
    vector_store = VectorStore(
        collection_name="demo_collection",
        persist_dir="knowledge_base"
    )
    vector_store.get_or_create_collection()
    added_count = vector_store.add_documents(documents, embeddings_model)
    print(f"Added {added_count} documents to vector store")

    # Step 3: Semantic search
    print("\n--- Step 4: Semantic Search (Test Retrieval) ---")

    test_queries = [
        "How many annual leaves do I get?",
        "What is the work from home policy?",
        "Can I carry over unused sick leaves?"
    ]

    for query in test_queries:
        print(f"\nQuery: '{query}'")
        print("-" * 60)

        # Create query embedding
        query_embedding = embeddings_model.embed_text(query)

        # Search
        results = vector_store.search(query_embedding=query_embedding, k=3)

        for i, result in enumerate(results, 1):
            print(f"{i}. [Similarity: {result['similarity']:.3f}] "
                  f"{result['text'][:60]}...")
            print(f"   Source: {result['metadata'].get('section', 'N/A')}")

    # Step 4: Show similarity computation
    print("\n--- Step 5: Understanding Similarity ---")

    # Compare two semantically similar texts
    text_a = "How many annual leaves?"
    text_b = "Annual leave entitlement"
    text_c = "Work from home policy"

    emb_a = embeddings_model.embed_text(text_a)
    emb_b = embeddings_model.embed_text(text_b)
    emb_c = embeddings_model.embed_text(text_c)

    sim_ab = EmbeddingModel.cosine_similarity(emb_a, emb_b)
    sim_ac = EmbeddingModel.cosine_similarity(emb_a, emb_c)

    print(f"Text A: '{text_a}'")
    print(f"Text B: '{text_b}'")
    print(f"Similarity A-B: {sim_ab:.3f} (similar topics)")
    print()
    print(f"Text A: '{text_a}'")
    print(f"Text C: '{text_c}'")
    print(f"Similarity A-C: {sim_ac:.3f} (different topics)")
    print(f"\nInsight: Similar topics have higher similarity scores!")

    print("\n" + "="*70)
    print("KEY INSIGHTS:")
    print("="*70)
    print("1. Each text gets converted to 384 numbers (embedding)")
    print("2. Semantically similar texts have similar embeddings")
    print("3. Similarity score = how related two texts are (0-1)")
    print("4. Vector DB enables fast search using these similarities")
    print("5. This is the foundation of semantic search!")
    print("="*70)


if __name__ == "__main__":
    demo_embeddings_and_vector_store()
