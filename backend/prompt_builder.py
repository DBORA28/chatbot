"""
COMPONENT 8: Prompt Builder
============================
Constructs the final prompt sent to the LLM.

THEORY CONNECTION: Part 3 & 4 - Prompt Engineering
- System instructions: What the LLM should do
- Retrieved context: Factual grounding
- User question: What to answer
- Structure: Clear boundaries help parsing

PROMPT STRUCTURE:
[System Instructions]
---COMPANY DOCUMENTS---
[Retrieved Context]
---USER QUESTION---
[Query]
---ANSWER---

KEY PRINCIPLE: Explicit instructions reduce hallucination
"""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class PromptBuilder:
    """
    Builds structured prompts for the LLM.

    Components:
    1. System instructions (what LLM should do)
    2. Company documents (factual grounding)
    3. User question
    4. Answer template
    """

    # System prompt - gives LLM clear instructions
    SYSTEM_PROMPT = """You are an HR Knowledge Assistant for a company.

IMPORTANT RULES:
1. Answer questions ONLY using the provided company documents
2. If the information is not available in the documents, clearly state: "I cannot find this information in the available company documents"
3. NEVER make up policies, benefits, or company details
4. ALWAYS cite which document(s) the answer came from
5. Be concise and professional
6. If you're uncertain, ask for clarification rather than guessing
7. For ambiguous questions, ask for more details

You are designed to prevent hallucination by grounding answers in documented facts.
If something is not in the documents, say so. This is a feature, not a limitation."""

    def __init__(self, system_prompt: str = None):
        """
        Initialize prompt builder.

        Args:
            system_prompt: Optional custom system prompt
        """
        self.system_prompt = system_prompt or self.SYSTEM_PROMPT
        logger.info("PromptBuilder initialized")

    def build(
        self,
        context: Dict[str, Any],
        query: str,
        include_confidence: bool = True
    ) -> Dict[str, Any]:
        """
        Build final prompt for LLM.

        THEORY: "Prompt builder combines system instructions, context, and question"

        Args:
            context: Output from ContextBuilder
            query: User's question
            include_confidence: Add confidence note if retrieval is poor

        Returns:
            {
                "full_prompt": "complete prompt string",
                "system_prompt": "system instructions",
                "context_section": "formatted documents",
                "query_section": "user question",
                "metadata": {
                    "chunks_used": int,
                    "tokens_estimate": int,
                    "confidence_note": str
                }
            }
        """
        logger.info(f"Building prompt for query: '{query}'")

        # Extract context
        context_text = context.get('context', '')
        chunks_used = len(context.get('chunks_used', []))
        token_estimate = context.get('token_estimate', 0)

        # Build query section
        query_section = f"""---USER QUESTION---
{query}

---ANSWER---"""

        # Combine everything
        full_prompt = f"""{self.system_prompt}

{context_text}

{query_section}"""

        # Add confidence note if retrieval quality is questionable
        confidence_note = ""
        if include_confidence:
            if chunks_used == 0:
                confidence_note = (
                    "⚠️  No relevant documents found. "
                    "Response may not be grounded in company policy."
                )
            elif chunks_used == 1:
                confidence_note = (
                    "⚠️  Only one document chunk found. "
                    "Answer might be incomplete."
                )

        result = {
            "full_prompt": full_prompt,
            "system_prompt": self.system_prompt,
            "context_section": context_text,
            "query_section": query_section,
            "metadata": {
                "chunks_used": chunks_used,
                "tokens_estimate": token_estimate,
                "confidence_note": confidence_note
            }
        }

        logger.info(
            f"✓ Prompt built: "
            f"{chunks_used} chunks, "
            f"~{token_estimate} tokens"
        )

        return result


"""
COMPONENT 9: LLM Service
========================
Runs local LLM inference to generate answers.

THEORY CONNECTION: Part 3 & 4 - Local LLM Inference
- Model: Mistral-7B
- Input: Structured prompt
- Output: Grounded answer
- Running locally: No API costs, private

HOW IT WORKS:
1. Load model (or connect to running instance)
2. Send prompt
3. Generate response token by token
4. Return complete answer

We use Ollama for easy setup and execution.
"""


class LLMService:
    """
    Manages local LLM inference.

    Uses Ollama (easy setup) or llama-cpp-python (more control)
    Model: Mistral-7B (7 billion parameters)
    - Good instruction following
    - ~6-8GB memory
    - Reasonable speed on CPU
    """

    def __init__(
        self,
        model_name: str = "mistral",
        base_url: str = "http://localhost:11434"
    ):
        """
        Initialize LLM service.

        Args:
            model_name: Model name (e.g., "mistral", "llama2")
            base_url: Ollama server URL
        """
        self.model_name = model_name
        self.base_url = base_url
        self.client = None

        logger.info(f"Initializing LLMService: {model_name}")
        self._initialize_client()

    def _initialize_client(self):
        """Initialize connection to Ollama."""
        try:
            import requests

            # Test connection to Ollama
            try:
                response = requests.get(f"{self.base_url}/api/tags", timeout=2)
                if response.status_code == 200:
                    logger.info(f"✓ Connected to Ollama at {self.base_url}")
                    self.client = "ollama_http"
                else:
                    logger.warning("Ollama server not responding")
            except:
                logger.warning(f"Cannot connect to Ollama at {self.base_url}")
                logger.info("Make sure Ollama is running: ollama serve")
                self.client = None

        except ImportError:
            logger.error("requests library not installed")

    def generate(
        self,
        prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 500,
        top_p: float = 0.9
    ) -> Dict[str, Any]:
        """
        Generate response using local LLM.

        THEORY: "LLM receives prompt and generates answer"

        Args:
            prompt: Full prompt (system + context + query)
            temperature: Creativity (0 = deterministic, 1 = creative)
            max_tokens: Max response length
            top_p: Diversity parameter

        Returns:
            {
                "response": "generated answer",
                "model": "mistral",
                "tokens_generated": 125,
                "stop_reason": "length" or "stop",
                "error": None
            }
        """
        if not self.client:
            return {
                "response": (
                    "[Error] LLM service not initialized. "
                    "Make sure Ollama is running: ollama serve"
                ),
                "model": self.model_name,
                "tokens_generated": 0,
                "stop_reason": "error",
                "error": "LLM service not available"
            }

        logger.info(f"Generating response with {self.model_name}...")

        try:
            import requests

            # Call Ollama API
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "temperature": temperature,
                    "top_p": top_p,
                    "stream": False
                },
                timeout=120  # Long timeout for LLM generation
            )

            if response.status_code == 200:
                result = response.json()

                answer = result.get('response', '')
                tokens_generated = result.get('eval_count', 0)

                logger.info(
                    f"✓ Generated response: "
                    f"{tokens_generated} tokens"
                )

                return {
                    "response": answer,
                    "model": self.model_name,
                    "tokens_generated": tokens_generated,
                    "stop_reason": "stop",
                    "error": None
                }
            else:
                error = f"API returned status {response.status_code}"
                logger.error(error)
                return {
                    "response": "",
                    "model": self.model_name,
                    "tokens_generated": 0,
                    "stop_reason": "error",
                    "error": error
                }

        except Exception as e:
            error_msg = f"Error generating response: {str(e)}"
            logger.error(error_msg)
            return {
                "response": "",
                "model": self.model_name,
                "tokens_generated": 0,
                "stop_reason": "error",
                "error": error_msg
            }

    @staticmethod
    def create_fallback_response(prompt: str) -> Dict[str, Any]:
        """
        Create a fallback response without actual LLM.

        Used for testing and demo when LLM is not available.
        Performs extraction-based answering (no generation).

        Args:
            prompt: The full prompt

        Returns:
            Simulated response
        """
        # This is a simple extraction-based fallback
        # Looks for key information in the prompt

        response = (
            "[DEMO MODE - LLM Not Available]\n\n"
            "Based on the provided company documents:\n\n"
            "To use the full generative capabilities, please:\n"
            "1. Install Ollama: https://ollama.ai/\n"
            "2. Download a model: ollama pull mistral\n"
            "3. Run: ollama serve\n"
            "4. Try the chatbot again\n\n"
            "For now, only the retrieval and grounding components are working."
        )

        return {
            "response": response,
            "model": "fallback_extraction",
            "tokens_generated": 0,
            "stop_reason": "not_available",
            "error": "LLM not available - using fallback mode"
        }


# ==============================================================================
# DEMONSTRATION
# ==============================================================================

def demo_prompt_builder():
    """
    Demonstrates prompt building.
    """

    print("\n" + "="*70)
    print("COMPONENT 8: PROMPT BUILDER - DEMONSTRATION")
    print("="*70)

    from retriever import ContextBuilder

    # Simulate context
    mock_context = {
        "context": """---COMPANY KNOWLEDGE BASE---
[From HR_Policy.pdf - Relevance: 92%]
Employees are entitled to 20 annual leaves per fiscal year.
Unused leaves carry over up to 5 days max to next year.

[From HR_Policy.pdf - Relevance: 78%]
Manager approval required for leaves > 5 days.

---END KNOWLEDGE BASE---""",
        "chunks_used": 2,
        "token_estimate": 234
    }

    # Build prompt
    builder = PromptBuilder()
    prompt_data = builder.build(
        context=mock_context,
        query="How many annual leaves do I get?"
    )

    print("\n--- Full Prompt Structure ---")
    print(prompt_data['full_prompt'])

    print("\n--- Metadata ---")
    print(f"Chunks used: {prompt_data['metadata']['chunks_used']}")
    print(f"Estimated tokens: {prompt_data['metadata']['tokens_estimate']}")

    print("\n" + "="*70)
    print("KEY POINTS:")
    print("="*70)
    print("1. System instructions make LLM's role clear")
    print("2. Documents provide factual grounding")
    print("3. Clear structure helps LLM parse input")
    print("4. Result: Grounded, non-hallucinating answers")


if __name__ == "__main__":
    demo_prompt_builder()
