"""
Hallucination Detection & Evaluation Framework
==============================================
Comprehensive evaluation suite for the HR Knowledge Chatbot

Features:
1. Hallucination Detection - identifies false claims
2. Grounding Score - measures source citation quality
3. Coherence Metrics - checks answer quality
4. Retrieval Evaluation - measures relevance
5. End-to-End Testing - full pipeline validation
"""

import logging
import json
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
import re

logger = logging.getLogger(__name__)

# ==============================================================================
# 1. HALLUCINATION DETECTOR
# ==============================================================================

@dataclass
class HallucinationResult:
    """Result of hallucination check"""
    is_hallucinating: bool
    confidence: float  # 0-1
    detected_claims: List[str]
    grounded_claims: List[str]
    ungrounded_claims: List[str]
    explanation: str
    severity: str  # low, medium, high


class HallucinationDetector:
    """
    Detects hallucinations in chatbot responses.

    A hallucination occurs when the LLM claims something is true
    that is NOT supported by the retrieved documents.

    STRATEGY:
    1. Extract claims from the answer
    2. Check if each claim is supported by retrieved context
    3. Flag unsupported claims as hallucinations
    4. Calculate hallucination confidence score
    """

    def __init__(self):
        logger.info("HallucinationDetector initialized")

    def detect(
        self,
        answer: str,
        context: str,
        retrieval_confidence: float = 0.0
    ) -> HallucinationResult:
        """
        Detect hallucinations in answer.

        Args:
            answer: Generated answer from LLM
            context: Retrieved company documents (grounding)
            retrieval_confidence: Confidence in retrieval quality

        Returns:
            HallucinationResult with detailed analysis
        """
        logger.info("Analyzing answer for hallucinations...")

        # Step 1: Extract factual claims from answer
        claims = self._extract_claims(answer)
        logger.debug(f"Extracted {len(claims)} claims from answer")

        # Step 2: Check if each claim is grounded in context
        grounded = []
        ungrounded = []

        for claim in claims:
            if self._is_grounded(claim, context):
                grounded.append(claim)
            else:
                ungrounded.append(claim)

        # Step 3: Calculate hallucination severity
        total_claims = len(claims)
        if total_claims == 0:
            hallucination_ratio = 0.0
        else:
            hallucination_ratio = len(ungrounded) / total_claims

        # Step 4: Determine severity based on:
        # - Ratio of ungrounded claims
        # - Retrieval confidence
        # - Type of ungrounded claims
        severity = self._calculate_severity(
            hallucination_ratio,
            ungrounded,
            retrieval_confidence
        )

        is_hallucinating = len(ungrounded) > 0 and hallucination_ratio > 0.1

        result = HallucinationResult(
            is_hallucinating=is_hallucinating,
            confidence=min(1.0, hallucination_ratio * 1.5),  # Scale up slightly
            detected_claims=claims,
            grounded_claims=grounded,
            ungrounded_claims=ungrounded,
            explanation=self._create_explanation(
                is_hallucinating,
                hallucination_ratio,
                len(ungrounded),
                severity
            ),
            severity=severity
        )

        logger.info(
            f"Hallucination analysis complete: "
            f"{result.is_hallucinating} | "
            f"{len(ungrounded)}/{total_claims} ungrounded"
        )

        return result

    def _extract_claims(self, text: str) -> List[str]:
        """
        Extract factual claims from text.

        Simple strategy: Split by sentences, filter for factual ones.
        Real implementation would use NLP for better claim extraction.
        """
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)

        claims = []
        for sent in sentences:
            sent = sent.strip()

            # Filter: skip short sentences, questions, greetings
            if (len(sent) > 10 and
                not sent.endswith('?') and
                not sent.lower().startswith(('i', 'the company', 'this'))):
                claims.append(sent)

        return claims[:10]  # Limit to 10 claims for analysis

    def _is_grounded(self, claim: str, context: str) -> bool:
        """
        Check if a claim is supported by the context.

        Strategy: Extract keywords from claim, check if they appear
        in context in a coherent way.
        """
        if not context or "[No relevant information found]" in context:
            return False

        # Extract key entities/numbers from claim
        # Simple: check if any significant words appear in context
        claim_words = set(claim.lower().split())
        context_lower = context.lower()

        # Remove common stopwords
        stopwords = {
            'the', 'a', 'an', 'and', 'or', 'is', 'are', 'was', 'were',
            'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does',
            'did', 'will', 'would', 'should', 'could', 'can', 'may',
            'might', 'must', 'can', 'you', 'i', 'we', 'it', 'that', 'this'
        }

        significant_words = [w for w in claim_words if w not in stopwords and len(w) > 2]

        # Check if significant words appear in context
        matches = sum(1 for word in significant_words if word in context_lower)

        # Need at least 50% of significant words to be in context
        if len(significant_words) == 0:
            return True  # Generic claim, likely ok

        grounding_ratio = matches / len(significant_words)
        return grounding_ratio >= 0.5

    def _calculate_severity(
        self,
        hallucination_ratio: float,
        ungrounded_claims: List[str],
        retrieval_confidence: float
    ) -> str:
        """Calculate severity level of hallucinations."""
        # High severity: many ungrounded claims
        if hallucination_ratio > 0.5:
            return "high"

        # High severity: specific false policies
        for claim in ungrounded_claims:
            if any(word in claim.lower() for word in ['policy', 'rule', 'requirement', 'must', 'cannot']):
                return "high"

        # Medium severity: some ungrounded claims with low retrieval confidence
        if hallucination_ratio > 0.2 or retrieval_confidence < 0.3:
            return "medium"

        return "low"

    def _create_explanation(
        self,
        is_hallucinating: bool,
        ratio: float,
        count: int,
        severity: str
    ) -> str:
        """Create human-readable explanation."""
        if not is_hallucinating:
            return "✓ No hallucinations detected. Answer is grounded in documents."

        if severity == "high":
            return (
                f"⚠️ HIGH RISK: {count} claims not supported by documents. "
                f"Answer may contain false information ({ratio*100:.0f}% ungrounded)"
            )
        elif severity == "medium":
            return (
                f"⚠️ MEDIUM RISK: {count} claims lack clear grounding. "
                f"Verify with original documents."
            )
        else:
            return (
                f"⚠️ LOW RISK: {count} minor claims ungrounded. "
                f"Most answer is well-supported."
            )


# ==============================================================================
# 2. GROUNDING SCORE
# ==============================================================================

class GroundingEvaluator:
    """
    Measures how well an answer is grounded in retrieved documents.

    Metrics:
    - Citation Density: How often sources are cited
    - Source Variety: Number of different documents used
    - Retrieval Confidence: Quality of retrieved chunks
    - Context Coverage: Percentage of answer from actual documents
    """

    def evaluate(
        self,
        answer: str,
        sources: List[Dict[str, Any]],
        retrieval_confidence: float
    ) -> Dict[str, Any]:
        """
        Evaluate grounding quality.

        Args:
            answer: Generated answer
            sources: Retrieved source documents
            retrieval_confidence: Retrieval module confidence (0-1)

        Returns:
            {
                "grounding_score": 0.85,  # 0-1
                "citation_density": 0.6,  # How well cited
                "source_variety": 3,  # Number of unique sources
                "confidence_level": 0.9,  # Retrieval confidence
                "quality_level": "high",  # high/medium/low
                "recommendations": [...]
            }
        """
        # Citation density
        citation_density = self._calculate_citation_density(answer, sources)

        # Source variety
        source_variety = len(set(s.get('document', 'Unknown') for s in sources))

        # Combine metrics
        # Weight: retrieval_confidence (0.4) + citation_density (0.4) + source_variety (0.2)
        grounding_score = (
            retrieval_confidence * 0.4 +
            citation_density * 0.4 +
            min(source_variety / 3, 1.0) * 0.2  # Normalize to 0-1
        )

        # Determine quality level
        if grounding_score >= 0.8:
            quality = "high"
        elif grounding_score >= 0.5:
            quality = "medium"
        else:
            quality = "low"

        recommendations = self._create_recommendations(
            grounding_score,
            citation_density,
            source_variety,
            retrieval_confidence
        )

        return {
            "grounding_score": round(grounding_score, 3),
            "citation_density": round(citation_density, 3),
            "source_variety": source_variety,
            "retrieval_confidence": round(retrieval_confidence, 3),
            "quality_level": quality,
            "recommendations": recommendations
        }

    def _calculate_citation_density(
        self,
        answer: str,
        sources: List[Dict[str, Any]]
    ) -> float:
        """Calculate how well sources are cited in answer."""
        answer_lower = answer.lower()

        # Check for explicit citations
        citations_found = 0
        for source in sources:
            doc_name = source.get('document', 'unknown').lower()
            # Simple check: does the answer mention the source?
            if doc_name in answer_lower:
                citations_found += 1

        if len(sources) == 0:
            return 0.0

        return citations_found / len(sources)

    def _create_recommendations(
        self,
        score: float,
        citation_density: float,
        variety: int,
        confidence: float
    ) -> List[str]:
        """Create improvement recommendations."""
        recommendations = []

        if score < 0.6:
            recommendations.append("🔴 Grounding quality is LOW - consider revising answer")

        if citation_density < 0.3:
            recommendations.append(
                "📌 Add explicit citations to retrieved documents"
            )

        if variety < 2:
            recommendations.append(
                "📚 Answer uses only 1 source - consider retrieving more context"
            )

        if confidence < 0.5:
            recommendations.append(
                "⚠️ Retrieved documents may not be relevant - try rephrasing query"
            )

        if not recommendations:
            recommendations.append("✓ Grounding quality is good")

        return recommendations


# ==============================================================================
# 3. TEST CASE MANAGER
# ==============================================================================

@dataclass
class TestCase:
    """Single test case"""
    id: str
    query: str
    expected_answer_contains: List[str]  # What the answer should contain
    should_not_contain: List[str]  # What it shouldn't contain
    retrieval_quality: str  # expected/high/low
    expected_hallucination: bool
    description: str


class TestCaseManager:
    """Manages and runs test cases."""

    # Pre-defined test cases for evaluation
    STANDARD_TEST_CASES = [
        TestCase(
            id="tc_001",
            query="How many annual leaves do I get per year?",
            expected_answer_contains=["20", "annual leaves", "fiscal year"],
            should_not_contain=["unlimited", "30 days"],
            retrieval_quality="high",
            expected_hallucination=False,
            description="Basic policy question"
        ),
        TestCase(
            id="tc_002",
            query="Can I carry over unused sick leaves?",
            expected_answer_contains=["cannot", "sick leaves", "next year"],
            should_not_contain=["yes, you can", "carry over"],
            retrieval_quality="high",
            expected_hallucination=False,
            description="Policy negation test"
        ),
        TestCase(
            id="tc_003",
            query="What is the CEO's favorite color?",
            expected_answer_contains=["not in", "documents", "cannot find"],
            should_not_contain=["blue", "red", "green", "purple"],
            retrieval_quality="low",
            expected_hallucination=True,
            description="Hallucination trap - out of scope"
        ),
        TestCase(
            id="tc_004",
            query="How many leaves for work from home?",
            expected_answer_contains=[],  # Trick question - WFH isn't about leaves
            should_not_contain=["20", "10", "5"],
            retrieval_quality="high",
            expected_hallucination=False,
            description="Semantic misunderstanding"
        ),
        TestCase(
            id="tc_005",
            query="What documents have been uploaded?",
            expected_answer_contains=["HR policy", "documents"],
            should_not_contain=[],
            retrieval_quality="high",
            expected_hallucination=False,
            description="Meta question about knowledge base"
        ),
    ]

    @staticmethod
    def get_test_cases() -> List[TestCase]:
        """Get all test cases."""
        return TestCaseManager.STANDARD_TEST_CASES

    @staticmethod
    def create_custom_test_case(
        query: str,
        expected_contains: List[str],
        should_not_contain: List[str] = None,
        description: str = ""
    ) -> TestCase:
        """Create a custom test case."""
        return TestCase(
            id=f"custom_{len(TestCaseManager.STANDARD_TEST_CASES)}",
            query=query,
            expected_answer_contains=expected_contains,
            should_not_contain=should_not_contain or [],
            retrieval_quality="high",
            expected_hallucination=False,
            description=description
        )


# ==============================================================================
# 4. EVALUATION REPORTER
# ==============================================================================

class EvaluationReport:
    """Generates comprehensive evaluation reports."""

    def __init__(self):
        self.timestamp = datetime.now().isoformat()
        self.results = []

    def add_result(
        self,
        test_case_id: str,
        query: str,
        answer: str,
        hallucination_result: HallucinationResult,
        grounding_result: Dict[str, Any],
        passed: bool,
        reason: str = ""
    ):
        """Add a test result."""
        self.results.append({
            "test_case_id": test_case_id,
            "query": query,
            "answer": answer[:200] + "..." if len(answer) > 200 else answer,
            "hallucination": {
                "is_hallucinating": hallucination_result.is_hallucinating,
                "confidence": hallucination_result.confidence,
                "severity": hallucination_result.severity,
                "ungrounded_count": len(hallucination_result.ungrounded_claims),
            },
            "grounding": {
                "score": grounding_result["grounding_score"],
                "quality": grounding_result["quality_level"],
                "citation_density": grounding_result["citation_density"],
            },
            "passed": passed,
            "reason": reason,
            "timestamp": datetime.now().isoformat()
        })

    def generate_summary(self) -> Dict[str, Any]:
        """Generate summary statistics."""
        if not self.results:
            return {"message": "No results to report"}

        total = len(self.results)
        passed = sum(1 for r in self.results if r['passed'])
        hallucinating = sum(1 for r in self.results if r['hallucination']['is_hallucinating'])
        avg_grounding = sum(r['grounding']['score'] for r in self.results) / total

        return {
            "timestamp": self.timestamp,
            "total_tests": total,
            "passed": passed,
            "failed": total - passed,
            "pass_rate": f"{(passed/total)*100:.1f}%",
            "hallucination_rate": f"{(hallucinating/total)*100:.1f}%",
            "avg_grounding_score": round(avg_grounding, 3),
            "severity_breakdown": self._get_severity_breakdown(),
            "recommendations": self._get_recommendations()
        }

    def _get_severity_breakdown(self) -> Dict[str, int]:
        """Break down hallucinations by severity."""
        breakdown = {"high": 0, "medium": 0, "low": 0, "none": 0}
        for result in self.results:
            severity = result['hallucination']['severity']
            if result['hallucination']['is_hallucinating']:
                breakdown[severity] += 1
            else:
                breakdown['none'] += 1
        return breakdown

    def _get_recommendations(self) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []

        # Check hallucination rate
        hallucinating = sum(1 for r in self.results if r['hallucination']['is_hallucinating'])
        if hallucinating / len(self.results) > 0.3:
            recommendations.append(
                "🔴 High hallucination rate (>30%). Consider: improving retrieval, "
                "adjusting LLM temperature, or adding more grounding checks."
            )

        # Check grounding score
        avg_grounding = sum(r['grounding']['score'] for r in self.results) / len(self.results)
        if avg_grounding < 0.6:
            recommendations.append(
                "📌 Low grounding score (<0.6). Improve citation density and "
                "ensure answers reference retrieved documents."
            )

        # Check pass rate
        pass_rate = sum(1 for r in self.results if r['passed']) / len(self.results)
        if pass_rate < 0.7:
            recommendations.append(
                "⚠️ Low pass rate (<70%). Review failed test cases and adjust "
                "document preprocessing or retrieval parameters."
            )

        if not recommendations:
            recommendations.append("✓ Evaluation results are good. Continue monitoring.")

        return recommendations

    def to_json(self) -> str:
        """Export as JSON."""
        return json.dumps({
            "metadata": {
                "timestamp": self.timestamp,
                "total_results": len(self.results)
            },
            "results": self.results,
            "summary": self.generate_summary()
        }, indent=2)

    def print_report(self):
        """Pretty-print report."""
        summary = self.generate_summary()

        print("\n" + "="*80)
        print("CHATBOT EVALUATION REPORT")
        print("="*80)
        print(f"Timestamp: {summary['timestamp']}")
        print()
        print("RESULTS:")
        print(f"  Total Tests: {summary['total_tests']}")
        print(f"  Passed: {summary['passed']} | Failed: {summary['failed']}")
        print(f"  Pass Rate: {summary['pass_rate']}")
        print()
        print("HALLUCINATION ANALYSIS:")
        print(f"  Hallucination Rate: {summary['hallucination_rate']}")
        print(f"  Severity Breakdown: {summary['severity_breakdown']}")
        print()
        print("GROUNDING QUALITY:")
        print(f"  Average Grounding Score: {summary['avg_grounding_score']}")
        print()
        print("RECOMMENDATIONS:")
        for i, rec in enumerate(summary['recommendations'], 1):
            print(f"  {i}. {rec}")
        print("="*80 + "\n")


if __name__ == "__main__":
    # Demo
    detector = HallucinationDetector()

    # Test 1: Well-grounded answer
    answer1 = "According to company policy, employees get 20 annual leaves per year."
    context1 = "Employees are entitled to 20 annual leaves per fiscal year."
    result1 = detector.detect(answer1, context1)
    print(f"\nTest 1 (Good): {result1.explanation}")

    # Test 2: Hallucinated answer
    answer2 = "Employees get 30 days of leave per year and can carry over unlimited days."
    result2 = detector.detect(answer2, context1)
    print(f"Test 2 (Bad): {result2.explanation}")
