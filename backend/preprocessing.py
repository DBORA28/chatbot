"""
COMPONENT 2: Text Preprocessing
================================
Cleans and normalizes extracted text before chunking.

THEORY CONNECTION: Part 3 - Text Preprocessing
- Remove PDF artifacts (extra whitespace, page numbers, headers)
- Normalize whitespace
- Remove noise that doesn't contribute to meaning
- Preserve structure like sections and bullet points

WHY PREPROCESSING MATTERS:
Embeddings work better on clean, normalized text.
Noise in input = noise in embeddings = poor retrieval.

DATA FLOW:
Raw text from DocumentLoader → Preprocessing → Clean text → Chunking
"""

import re
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class TextPreprocessor:
    """
    Cleans and normalizes text before embedding.

    Operations:
    1. Remove extra whitespace
    2. Remove common PDF artifacts
    3. Normalize newlines
    4. Remove HTML/special characters (optional)
    5. Preserve document structure (sections, lists)
    """

    def __init__(self, preserve_structure: bool = True):
        """
        Initialize preprocessor.

        Args:
            preserve_structure: Keep section headers, bullet points, etc.
        """
        self.preserve_structure = preserve_structure

    def preprocess(self, text: str) -> str:
        """
        Main preprocessing pipeline.

        THEORY: "Preprocessing steps" from theory

        Args:
            text: Raw extracted text

        Returns:
            Cleaned text
        """
        logger.info(f"Starting preprocessing ({len(text)} chars input)")

        # Step 1: Remove extra whitespace
        text = self._remove_extra_whitespace(text)

        # Step 2: Remove common PDF artifacts
        text = self._remove_pdf_artifacts(text)

        # Step 3: Normalize newlines
        text = self._normalize_newlines(text)

        # Step 4: Remove problematic characters (but keep structure)
        text = self._clean_special_chars(text)

        # Step 5: Fix spacing around punctuation
        text = self._fix_punctuation_spacing(text)

        logger.info(f"Preprocessing complete ({len(text)} chars output)")
        return text

    def _remove_extra_whitespace(self, text: str) -> str:
        """
        Remove multiple consecutive spaces, tabs, etc.

        BEFORE: "Leaves  carry   over\n\n\n   to   next year"
        AFTER:  "Leaves carry over
                 to next year"
        """
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)

        # Replace multiple tabs with single space
        text = re.sub(r'\t+', ' ', text)

        return text

    def _remove_pdf_artifacts(self, text: str) -> str:
        """
        Remove common PDF extraction artifacts.

        Removes:
        - Page numbers (e.g., "Page 5")
        - Common headers/footers that repeat
        - Stray symbols from OCR errors
        """
        lines = text.split('\n')
        cleaned_lines = []

        for line in lines:
            # Skip common page markers and footers
            if re.match(r'^\s*(Page\s+\d+|---+|===+)', line):
                continue

            # Skip lines that are just page numbers
            if re.match(r'^\s*\d+\s*$', line):
                continue

            # Skip lines that are purely special characters
            if re.match(r'^[\s\-_=*#.]{5,}$', line):
                continue

            cleaned_lines.append(line)

        return '\n'.join(cleaned_lines)

    def _normalize_newlines(self, text: str) -> str:
        """
        Normalize inconsistent newline patterns.

        Preserves structure but removes excessive blank lines.
        """
        # Replace multiple newlines with max 2 (for paragraph breaks)
        text = re.sub(r'\n{3,}', '\n\n', text)

        # Preserve intentional newlines (single) for lists/structure
        return text

    def _clean_special_chars(self, text: str) -> str:
        """
        Remove problematic characters that confuse embeddings.

        Preserves:
        - Bullet points (-, *, •)
        - Dashes (-, --)
        - Commas, periods, colons
        - Parentheses

        Removes:
        - Control characters
        - Excessive Unicode symbols
        """
        # Remove control characters (but keep newlines)
        text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', ' ', text)

        # Remove excessive Unicode symbols but keep important ones
        # This is a balance - we want to preserve meaning
        # Remove: fancy quotes, excessive dashes, etc.
        replacements = {
            '"': '"',      # Fancy quotes to regular
            '"': '"',
            ''': "'",      # Fancy apostrophes to regular
            ''': "'",
            '…': '...',    # Ellipsis
            '–': '-',      # En-dash to hyphen
            '—': '-',      # Em-dash to hyphen
        }

        for old, new in replacements.items():
            text = text.replace(old, new)

        return text

    def _fix_punctuation_spacing(self, text: str) -> str:
        """
        Fix spacing around punctuation for readability.
        """
        # Remove space before period/comma
        text = re.sub(r'\s+([.,!?;:])', r'\1', text)

        # Ensure space after period/comma (except at line end)
        text = re.sub(r'([.,!?;:])([A-Za-z])', r'\1 \2', text)

        return text


"""
COMPONENT 3: Chunking
====================
Splits text into smaller pieces with overlap.

THEORY CONNECTION: Part 3 - Chunking (The Critical Step)
- Chunk size affects retrieval precision
- Overlap preserves context across boundaries
- Sentence-aware boundaries prevent cutting mid-thought

WHY CHUNKING MATTERS:
1. Embeddings work better on focused text (200-500 words)
2. LLMs have token limits - can't use entire document
3. Smaller chunks retrieve more precisely
4. Overlap balances context preservation

CHUNKING PARAMETERS (from theory):
- Chunk Size: 300-500 tokens (~200-400 words)
- Overlap: 10-20% of chunk size (50-100 tokens)
- Break at sentence/paragraph boundaries
"""


class ChunkingEngine:
    """
    Splits text into overlapping chunks.

    Key parameters:
    - chunk_size: Words per chunk (not tokens, for simplicity)
    - overlap_pct: Percentage overlap (0-50)
    - break_on_sentences: Try to break at sentence boundaries
    """

    def __init__(
        self,
        chunk_size: int = 400,          # Words per chunk
        overlap_pct: float = 0.15,      # 15% overlap
        break_on_sentences: bool = True # Sentence-aware breaking
    ):
        """
        Initialize chunking engine.

        Args:
            chunk_size: Target chunk size in words
            overlap_pct: Overlap percentage (0.1 = 10%)
            break_on_sentences: Break at sentence boundaries
        """
        self.chunk_size = chunk_size
        self.overlap_pct = overlap_pct
        self.overlap_words = int(chunk_size * overlap_pct)
        self.break_on_sentences = break_on_sentences

        logger.info(
            f"ChunkingEngine initialized: "
            f"chunk_size={chunk_size} words, "
            f"overlap={self.overlap_words} words ({overlap_pct*100}%)"
        )

    def chunk(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Split text into chunks with overlap.

        THEORY: "Chunking algorithm" from theory doc

        Args:
            text: Preprocessed text to chunk
            metadata: Optional metadata (document name, page, etc.)

        Returns:
            List of chunks:
            [
                {
                    "text": "chunk content...",
                    "chunk_id": 0,
                    "start_char": 0,
                    "end_char": 1234,
                    "word_count": 400,
                    "metadata": {...}
                },
                ...
            ]
        """
        logger.info(f"Starting chunking ({len(text)} chars, ~{len(text.split())} words)")

        if metadata is None:
            metadata = {}

        chunks = []

        # Split text into words
        words = text.split()

        if len(words) == 0:
            logger.warning("Empty text provided to chunking")
            return chunks

        # Calculate positions
        current_position = 0
        chunk_id = 0

        while current_position < len(words):
            # Calculate chunk boundaries
            chunk_start = max(0, current_position - self.overlap_words)
            chunk_end = min(len(words), current_position + self.chunk_size)

            # THEORY: "Sentence-aware chunking" - try to break at sentence boundary
            if self.break_on_sentences and chunk_end < len(words):
                chunk_end = self._find_sentence_break(words, chunk_end)

            # Extract chunk
            chunk_words = words[chunk_start:chunk_end]
            chunk_text = ' '.join(chunk_words)

            if chunk_text.strip():  # Only add non-empty chunks
                # Find original text positions (approximate)
                chunk_start_char = sum(len(w) + 1 for w in words[:chunk_start])
                chunk_end_char = sum(len(w) + 1 for w in words[:chunk_end])

                chunk = {
                    "text": chunk_text,
                    "chunk_id": chunk_id,
                    "start_word": chunk_start,
                    "end_word": chunk_end,
                    "start_char": chunk_start_char,
                    "end_char": chunk_end_char,
                    "word_count": len(chunk_words),
                    "metadata": {
                        **metadata,
                        "chunk_index": chunk_id,
                        "total_words": len(words)
                    }
                }

                chunks.append(chunk)

                logger.debug(
                    f"Chunk {chunk_id}: "
                    f"{len(chunk_words)} words, "
                    f"words[{chunk_start}:{chunk_end}]"
                )

                chunk_id += 1

            # Move to next chunk position
            current_position += self.chunk_size - self.overlap_words

        logger.info(
            f"✓ Chunking complete: "
            f"{len(chunks)} chunks created "
            f"(avg {sum(c['word_count'] for c in chunks)//max(1, len(chunks))} words/chunk)"
        )

        return chunks

    def _find_sentence_break(self, words: List[str], position: int) -> int:
        """
        Find nearest sentence break (period, question mark, etc).

        THEORY: Prevents cutting text mid-sentence

        Args:
            words: List of words
            position: Current position in word list

        Returns:
            Position of nearest sentence boundary
        """
        # Look forward up to 50 words
        for i in range(position, min(position + 50, len(words))):
            word = words[i]
            # Check if word ends with sentence terminator
            if word.endswith(('.', '!', '?')):
                return i + 1

        # If no sentence break found, return original position
        return position


# ==============================================================================
# DEMONSTRATION
# ==============================================================================

def demo_preprocessing_and_chunking():
    """
    Demonstrates preprocessing and chunking pipeline.

    Shows:
    1. Raw text from document loader
    2. Preprocessing transforms
    3. Chunking creates overlapping pieces
    4. Final chunk structure
    """

    print("\n" + "="*70)
    print("COMPONENTS 2 & 3: PREPROCESSING & CHUNKING - DEMONSTRATION")
    print("="*70)

    # Sample raw text (as it comes from document loader)
    raw_text = """

    ANNUAL LEAVE POLICY                                              Page 5


    Employees are entitled to 20 annual leaves per fiscal year.  Leaves carry over
    up to 5 days max to next year.  If you don't use carryover leaves by next year,
    they are forfeited.


    Manager approval required for leaves > 5 days.


    SICK LEAVE POLICY                                                Page 6


    Employees   are   entitled   to  10  sick  leaves  per  year.
    Sick leaves cannot be carried over to the next year.
    Medical certificate required for leaves > 3 consecutive days.
    """

    print("\n--- STEP 1: Raw Text (from Document Loader) ---")
    print(f"Input: {len(raw_text)} characters")
    print("Sample (first 300 chars):")
    print(repr(raw_text[:300]))

    # Preprocess
    print("\n--- STEP 2: Preprocessing ---")
    preprocessor = TextPreprocessor(preserve_structure=True)
    cleaned_text = preprocessor.preprocess(raw_text)

    print(f"Output: {len(cleaned_text)} characters")
    print("Sample:")
    print(cleaned_text)

    # Chunk
    print("\n--- STEP 3: Chunking (Overlap) ---")
    chunker = ChunkingEngine(
        chunk_size=50,          # 50 words per chunk (small for demo)
        overlap_pct=0.20,       # 20% overlap
        break_on_sentences=True
    )

    chunks = chunker.chunk(
        cleaned_text,
        metadata={
            "document": "HR_Policy_2024.pdf",
            "section": "Leave Policies"
        }
    )

    # Display chunks
    print(f"\nTotal chunks created: {len(chunks)}")

    for i, chunk in enumerate(chunks):
        print(f"\n--- Chunk {chunk['chunk_id']} ---")
        print(f"Words: {chunk['word_count']}")
        print(f"Text: {chunk['text'][:200]}...")
        print(f"Metadata: {chunk['metadata']}")

    print("\n" + "="*70)
    print("KEY INSIGHTS FROM DEMONSTRATION:")
    print("="*70)
    print("1. Preprocessing removed extra whitespace, page markers")
    print("2. Text is now clean and structured")
    print("3. Chunking created 50-word pieces with 20% overlap")
    print("4. Each chunk has metadata for source tracking")
    print("5. Next: These chunks will be embedded into vectors")
    print("="*70)

    return chunks


if __name__ == "__main__":
    demo_preprocessing_and_chunking()
