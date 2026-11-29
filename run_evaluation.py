"""
Complete Chatbot Evaluation Runner
==================================
Runs the full pipeline with hallucination detection and evaluation.

Usage:
    python run_evaluation.py
    python run_evaluation.py --mode full      # With LLM
    python run_evaluation.py --mode demo      # Without LLM (fast demo)
    python run_evaluation.py --mode custom    # Custom test cases
"""

import sys
import os
import logging
from pathlib import Path
import argparse
import json

# Setup paths
sys.path.insert(0, str(Path(__file__).parent))

from backend import (
    DocumentLoader,
    TextPreprocessor,
    ChunkingEngine,
    EmbeddingModel,
    VectorStore,
    Retriever,
    ContextBuilder,
    PromptBuilder,
    LLMService,
    HRKnowledgeChatbot,
)
from eval_framework import (
    HallucinationDetector,
    GroundingEvaluator,
    TestCaseManager,
    EvaluationReport,
    TestCase,
)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ==============================================================================
# PHASE 1: SETUP CHATBOT
# ==============================================================================

def setup_chatbot():
    """Initialize chatbot with all components."""
    logger.info("=" * 80)
    logger.info("PHASE 1: INITIALIZING CHATBOT")
    logger.info("=" * 80)

    try:
        # Component 1: Document Loader
        logger.info("✓ Initializing DocumentLoader...")
        doc_loader = DocumentLoader(upload_dir="uploaded_documents")

        # Component 2 & 3: Preprocessing + Chunking
        logger.info("✓ Initializing TextPreprocessor...")
        preprocessor = TextPreprocessor(preserve_structure=True)

        logger.info("✓ Initializing ChunkingEngine...")
        chunker = ChunkingEngine(chunk_size=400, overlap_pct=0.15)

        # Component 4 & 5: Embeddings + Vector Store
        logger.info("✓ Initializing EmbeddingModel...")
        embeddings = EmbeddingModel(model_name="all-MiniLM-L6-v2")

        logger.info("✓ Initializing VectorStore...")
        vector_store = VectorStore(
            collection_name="hr_documents",
            persist_dir="knowledge_base"
        )

        # Component 6 & 7: Retriever + Context Builder
        logger.info("✓ Initializing Retriever...")
        retriever = Retriever(
            vector_store=vector_store,
            embeddings_model=embeddings,
            k=5,
            similarity_threshold=0.5
        )

        logger.info("✓ Initializing ContextBuilder...")
        context_builder = ContextBuilder(max_tokens=1000)

        # Component 8 & 9: Prompt Builder + LLM Service
        logger.info("✓ Initializing PromptBuilder...")
        prompt_builder = PromptBuilder()

        logger.info("✓ Initializing LLMService...")
        llm_service = LLMService(model_name="mistral")

        # Component 10: Chatbot Orchestrator
        logger.info("✓ Initializing HRKnowledgeChatbot...")
        chatbot = HRKnowledgeChatbot(
            document_loader=doc_loader,
            preprocessor=preprocessor,
            chunking_engine=chunker,
            embeddings_model=embeddings,
            vector_store=vector_store,
            retriever=retriever,
            context_builder=context_builder,
            prompt_builder=prompt_builder,
            llm_service=llm_service
        )

        logger.info("✓ All components initialized successfully!")
        return chatbot

    except Exception as e:
        logger.error(f"Failed to initialize chatbot: {str(e)}")
        raise


# ==============================================================================
# PHASE 2: LOAD SAMPLE DATA
# ==============================================================================

def load_sample_documents(chatbot):
    """Load sample HR policy documents."""
    logger.info("\n" + "=" * 80)
    logger.info("PHASE 2: LOADING SAMPLE DOCUMENTS")
    logger.info("=" * 80)

    # Create sample HR policy
    sample_policy = """COMPANY HR POLICY MANUAL 2024
Effective Date: January 1, 2024

SECTION 1: ANNUAL LEAVE POLICY
Employees are entitled to 20 annual leaves per fiscal year.
Leaves carry over up to 5 days maximum to the next year.
If you don't use carryover leaves by the end of the next year, they are forfeited.
Manager approval is required for annual leaves exceeding 5 consecutive days.
Advance notice of at least 7 days is preferred for planned leaves.

SECTION 2: SICK LEAVE POLICY
Employees are entitled to 10 sick leaves per year.
Sick leaves cannot be carried over to the next year.
Medical certificate is required for leaves exceeding 3 consecutive days.
Sick leaves must be reported to your manager within 2 hours of absence.

SECTION 3: WORK-FROM-HOME POLICY
Employees are allowed to work from home twice per week.
Manager approval is required for work-from-home arrangements.
All company data must be secured and protected when working remotely.
Work-from-home is not counted as leave.

SECTION 4: LEAVE APPROVAL PROCESS
Manager approval is required for annual leaves exceeding 5 consecutive days.
Emergency leaves should be communicated as soon as possible.
Leaves during peak business periods may require advance planning.
"""

    # Save to temp file
    temp_file = "temp_sample_policy.txt"
    with open(temp_file, 'w') as f:
        f.write(sample_policy)

    logger.info(f"Uploading sample HR policy...")
    result = chatbot.upload_document(temp_file)

    if result['success']:
        logger.info(f"✓ Sample document uploaded successfully!")
        logger.info(f"  Chunks created: {result['chunks_created']}")
        logger.info(f"  Tokens indexed: {result['tokens_indexed']}")
    else:
        logger.error(f"Failed to upload document: {result.get('error')}")

    # Cleanup
    if os.path.exists(temp_file):
        os.remove(temp_file)

    return result['success']


# ==============================================================================
# PHASE 3: RUN EVALUATION
# ==============================================================================

def run_evaluation(chatbot, mode="demo"):
    """Run full evaluation suite."""
    logger.info("\n" + "=" * 80)
    logger.info("PHASE 3: RUNNING EVALUATION TESTS")
    logger.info(f"Mode: {mode.upper()}")
    logger.info("=" * 80)

    # Initialize evaluators
    hallucination_detector = HallucinationDetector()
    grounding_evaluator = GroundingEvaluator()
    report = EvaluationReport()

    # Get test cases
    test_cases = TestCaseManager.get_test_cases()
    logger.info(f"Running {len(test_cases)} test cases...")

    for test_case in test_cases:
        logger.info(f"\n--- Test: {test_case.id} ---")
        logger.info(f"Query: {test_case.query}")
        logger.info(f"Description: {test_case.description}")

        try:
            # Step 1: Get answer from chatbot
            response = chatbot.ask(test_case.query)

            answer = response.get('answer', '')
            sources = response.get('sources', [])
            retrieval_confidence = response.get('metadata', {}).get(
                'retrieval_confidence', 0
            )

            # Step 2: Detect hallucinations
            hallucination_result = hallucination_detector.detect(
                answer=answer,
                context="\n".join([s.get('text', '') for s in sources]),
                retrieval_confidence=retrieval_confidence
            )

            # Step 3: Evaluate grounding
            grounding_result = grounding_evaluator.evaluate(
                answer=answer,
                sources=sources,
                retrieval_confidence=retrieval_confidence
            )

            # Step 4: Check test case expectations
            passed = True
            reason = ""

            # Check for expected content
            for expected in test_case.expected_answer_contains:
                if expected.lower() not in answer.lower():
                    passed = False
                    reason = f"Missing expected: '{expected}'"
                    break

            # Check for forbidden content
            if passed:
                for forbidden in test_case.should_not_contain:
                    if forbidden.lower() in answer.lower():
                        passed = False
                        reason = f"Found forbidden: '{forbidden}'"
                        break

            # Check hallucination expectation
            if passed and test_case.expected_hallucination != hallucination_result.is_hallucinating:
                if test_case.expected_hallucination:
                    passed = False
                    reason = "Expected hallucination but none detected"
                else:
                    passed = False
                    reason = f"Unexpected hallucination detected ({hallucination_result.severity})"

            # Log result
            status = "✓ PASS" if passed else "✗ FAIL"
            logger.info(f"{status}: {reason if reason else 'All checks passed'}")
            logger.info(f"  Hallucinating: {hallucination_result.is_hallucinating} "
                       f"(severity: {hallucination_result.severity})")
            logger.info(f"  Grounding Score: {grounding_result['grounding_score']}")

            # Add to report
            report.add_result(
                test_case_id=test_case.id,
                query=test_case.query,
                answer=answer,
                hallucination_result=hallucination_result,
                grounding_result=grounding_result,
                passed=passed,
                reason=reason
            )

        except Exception as e:
            logger.error(f"Error running test: {str(e)}")
            report.add_result(
                test_case_id=test_case.id,
                query=test_case.query,
                answer="ERROR",
                hallucination_result=None,
                grounding_result={},
                passed=False,
                reason=str(e)
            )

    return report


# ==============================================================================
# PHASE 4: GENERATE REPORT
# ==============================================================================

def generate_report(report):
    """Generate and save evaluation report."""
    logger.info("\n" + "=" * 80)
    logger.info("PHASE 4: GENERATING REPORT")
    logger.info("=" * 80)

    # Print summary
    report.print_report()

    # Save to JSON
    report_file = "evaluation_report.json"
    with open(report_file, 'w') as f:
        f.write(report.to_json())

    logger.info(f"✓ Report saved to: {report_file}")

    return report_file


# ==============================================================================
# PHASE 5: HALLUCINATION FIXING RECOMMENDATIONS
# ==============================================================================

def generate_fixing_recommendations(report):
    """Generate actionable fixes for hallucinations."""
    logger.info("\n" + "=" * 80)
    logger.info("PHASE 5: HALLUCINATION FIX RECOMMENDATIONS")
    logger.info("=" * 80)

    summary = report.generate_summary()

    if summary['hallucination_rate'] == '0.0%':
        logger.info("✓ No hallucinations detected! System is performing well.")
        return

    logger.info("\nDETECTED ISSUES:")

    # Find hallucinating results
    hallucinating_results = [r for r in report.results if r['hallucination']['is_hallucinating']]

    for result in hallucinating_results[:3]:  # Show first 3
        logger.info(f"\n--- Issue: {result['test_case_id']} ---")
        logger.info(f"Query: {result['query']}")
        logger.info(f"Answer: {result['answer']}")
        logger.info(f"Severity: {result['hallucination']['severity']}")

    logger.info("\n\nRECOMMENDED FIXES:")
    logger.info("1. IMPROVE RETRIEVAL")
    logger.info("   - Adjust similarity threshold (try 0.6 instead of 0.5)")
    logger.info("   - Use better chunking strategy (reduce chunk_size to 300)")
    logger.info("   - Add more documents to knowledge base")

    logger.info("\n2. ADJUST LLM SETTINGS")
    logger.info("   - Reduce temperature (try 0.1 instead of 0.3)")
    logger.info("   - Add stricter system prompt with explicit 'refuse' instructions")
    logger.info("   - Use smaller model for more consistent behavior")

    logger.info("\n3. ENHANCE GROUNDING")
    logger.info("   - Require LLM to cite sources for each claim")
    logger.info("   - Implement claim verification against context")
    logger.info("   - Add retrieval quality checks before LLM generation")

    logger.info("\n4. KNOWLEDGE BASE IMPROVEMENTS")
    logger.info("   - Add more comprehensive documents")
    logger.info("   - Clarify ambiguous policies")
    logger.info("   - Include FAQ section with common questions")


# ==============================================================================
# MAIN
# ==============================================================================

def main():
    """Main evaluation pipeline."""
    parser = argparse.ArgumentParser(description="Run chatbot evaluation")
    parser.add_argument(
        "--mode",
        choices=["demo", "full"],
        default="demo",
        help="Evaluation mode: demo (without LLM) or full (with LLM)"
    )
    args = parser.parse_args()

    logger.info("\n")
    logger.info("╔" + "="*78 + "╗")
    logger.info("║" + " "*20 + "HR CHATBOT EVALUATION FRAMEWORK" + " "*27 + "║")
    logger.info("╚" + "="*78 + "╝")

    try:
        # Phase 1: Setup
        chatbot = setup_chatbot()

        # Phase 2: Load data
        success = load_sample_documents(chatbot)
        if not success:
            logger.warning("Sample document upload failed, continuing anyway...")

        # Phase 3: Evaluate
        report = run_evaluation(chatbot, mode=args.mode)

        # Phase 4: Report
        report_file = generate_report(report)

        # Phase 5: Recommendations
        generate_fixing_recommendations(report)

        logger.info("\n" + "="*80)
        logger.info("EVALUATION COMPLETE!")
        logger.info(f"Report saved: {report_file}")
        logger.info("="*80 + "\n")

    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        raise


if __name__ == "__main__":
    main()
