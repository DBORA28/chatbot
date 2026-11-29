"""
Backend Package: HR Knowledge Chatbot

Implements complete RAG pipeline with 10 components:
1. document_loader - Load and extract text from files
2. preprocessing - Clean and normalize text
3. chunking - Split into overlapping pieces (in preprocessing.py)
4. embeddings - Convert text to vectors (in embeddings.py)
5. vector_store - Store embeddings in ChromaDB (in embeddings.py)
6. retriever - Semantic search (in retriever.py)
7. context_builder - Assemble context (in retriever.py)
8. prompt_builder - Create LLM prompt (in prompt_builder.py)
9. llm_service - Local LLM inference (in prompt_builder.py)
10. chatbot - Orchestrate pipeline (in chatbot.py)
"""

from .document_loader import DocumentLoader
from .preprocessing import TextPreprocessor, ChunkingEngine
from .embeddings import EmbeddingModel, VectorStore
from .retriever import Retriever, ContextBuilder
from .prompt_builder import PromptBuilder, LLMService
from .chatbot import HRKnowledgeChatbot

__version__ = "1.0.0"
__all__ = [
    "DocumentLoader",
    "TextPreprocessor",
    "ChunkingEngine",
    "EmbeddingModel",
    "VectorStore",
    "Retriever",
    "ContextBuilder",
    "PromptBuilder",
    "LLMService",
    "HRKnowledgeChatbot",
]
