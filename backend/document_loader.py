"""
COMPONENT 1: Document Loader
===============================
Responsible for:
1. Accepting uploaded files
2. Validating file type and size
3. Extracting text from PDF, DOCX, TXT
4. Preserving metadata (document name, pages, sections)

THEORY CONNECTION: Part 3 - Text Extraction
- Different file formats need different extraction methods
- Text-based PDF → extract directly
- DOCX → use document structure
- TXT → read directly

WHAT IT DOES:
- File comes in → Validate → Extract text → Return structured data
"""

import os
from typing import Optional, Dict, List, Any
from pathlib import Path
import logging

# PDF extraction
try:
    import pdfplumber
    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False
    print("⚠️  pdfplumber not installed. PDF support disabled.")

# DOCX extraction
try:
    from docx import Document
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False
    print("⚠️  python-docx not installed. DOCX support disabled.")

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentLoader:
    """
    Loads documents and extracts text.

    Supported formats:
    - PDF (text-based, not scanned/OCR)
    - DOCX (Microsoft Word)
    - TXT (plain text)

    Returns:
    - Extracted text
    - Document metadata (name, pages, source)
    - Structured chunks of content
    """

    # Configuration for file handling
    SUPPORTED_FORMATS = {".pdf", ".docx", ".txt"}
    MAX_FILE_SIZE_MB = 50

    def __init__(self, upload_dir: str = "uploaded_documents"):
        """
        Initialize document loader.

        Args:
            upload_dir: Directory to store uploaded files temporarily
        """
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"DocumentLoader initialized. Upload dir: {self.upload_dir}")

    def load_file(self, file_path: str) -> Dict[str, Any]:
        """
        Main entry point: Load a document and extract text.

        THEORY: This is the "File Upload" and "Backend Receives File" steps
        from Workflow A (Document Upload Workflow)

        Args:
            file_path: Path to the uploaded file

        Returns:
            {
                "success": bool,
                "document_name": str,
                "text": str,              # Full extracted text
                "pages": int,             # Number of pages (if applicable)
                "file_type": str,         # pdf, docx, txt
                "metadata": dict,         # Additional info
                "error": str              # Error message if failed
            }
        """
        try:
            # Step 1: Validate file
            validation = self._validate_file(file_path)
            if not validation["valid"]:
                return {
                    "success": False,
                    "error": validation["error"],
                    "document_name": Path(file_path).name
                }

            file_ext = Path(file_path).suffix.lower()
            document_name = Path(file_path).stem  # Filename without extension

            # Step 2: Extract text based on file type
            # THEORY: This maps to "Text Extraction" component
            logger.info(f"Extracting text from {document_name}{file_ext}")

            if file_ext == ".pdf":
                result = self._extract_pdf(file_path)
            elif file_ext == ".docx":
                result = self._extract_docx(file_path)
            elif file_ext == ".txt":
                result = self._extract_txt(file_path)
            else:
                return {
                    "success": False,
                    "error": f"Unsupported format: {file_ext}"
                }

            # Add metadata
            result["document_name"] = document_name
            result["file_type"] = file_ext.lstrip(".")
            result["success"] = True

            logger.info(
                f"✓ Successfully extracted text from {document_name} "
                f"({result.get('pages', '?')} pages, "
                f"{len(result['text'])} characters)"
            )

            return result

        except Exception as e:
            logger.error(f"Error loading file {file_path}: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "document_name": Path(file_path).name if file_path else "unknown"
            }

    def _validate_file(self, file_path: str) -> Dict[str, Any]:
        """
        Validate file before processing.

        THEORY: "File Validation" step - checks before proceeding

        Returns:
            {
                "valid": bool,
                "error": str  # Only if not valid
            }
        """
        path = Path(file_path)

        # Check file exists
        if not path.exists():
            return {"valid": False, "error": f"File not found: {file_path}"}

        # Check file extension
        if path.suffix.lower() not in self.SUPPORTED_FORMATS:
            return {
                "valid": False,
                "error": f"Unsupported format. Supported: {self.SUPPORTED_FORMATS}"
            }

        # Check file size
        file_size_mb = path.stat().st_size / (1024 * 1024)
        if file_size_mb > self.MAX_FILE_SIZE_MB:
            return {
                "valid": False,
                "error": f"File too large ({file_size_mb:.1f}MB > {self.MAX_FILE_SIZE_MB}MB)"
            }

        return {"valid": True}

    def _extract_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text from PDF file.

        THEORY: PDF Extraction section
        - Reads each page sequentially
        - Preserves page numbers for source attribution
        - Handles text-based PDFs only (not scanned/OCR)

        Returns:
            {
                "text": str,              # Full extracted text
                "pages": int,             # Number of pages
                "page_contents": List,    # Text per page
                "metadata": dict          # PDF metadata
            }
        """
        if not HAS_PDFPLUMBER:
            raise ImportError(
                "pdfplumber is required for PDF extraction. "
                "Install with: pip install pdfplumber"
            )

        logger.info(f"Opening PDF: {file_path}")

        all_text = []
        page_contents = []
        total_pages = 0

        try:
            with pdfplumber.open(file_path) as pdf:
                total_pages = len(pdf.pages)
                logger.info(f"PDF has {total_pages} pages")

                # Extract text from each page
                for page_num, page in enumerate(pdf.pages, 1):
                    # THEORY: "Extract text from PDF" step
                    # pdfplumber handles the PDF parsing internally

                    page_text = page.extract_text()

                    if page_text:
                        # Add page marker for source attribution
                        page_with_marker = f"[Page {page_num}]\n{page_text}"
                        all_text.append(page_with_marker)
                        page_contents.append({
                            "page": page_num,
                            "text": page_text,
                            "char_count": len(page_text)
                        })
                        logger.debug(
                            f"  Page {page_num}: {len(page_text)} characters"
                        )

        except Exception as e:
            logger.error(f"Error reading PDF: {str(e)}")
            raise

        # Combine all pages
        full_text = "\n".join(all_text)

        return {
            "text": full_text,
            "pages": total_pages,
            "page_contents": page_contents,
            "metadata": {
                "total_pages": total_pages,
                "source": "pdfplumber",
                "text_based": True
            }
        }

    def _extract_docx(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text from DOCX (Microsoft Word) file.

        THEORY: DOCX Extraction section
        - Uses python-docx library
        - Reads document structure (paragraphs, tables)
        - Preserves formatting hints (bold, etc.)

        Returns:
            {
                "text": str,
                "pages": int,
                "metadata": dict
            }
        """
        if not HAS_DOCX:
            raise ImportError(
                "python-docx is required for DOCX extraction. "
                "Install with: pip install python-docx"
            )

        logger.info(f"Opening DOCX: {file_path}")

        try:
            doc = Document(file_path)

            # Extract paragraphs
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():  # Skip empty paragraphs
                    paragraphs.append(para.text)

            # Extract tables
            tables_text = []
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(
                        cell.text.strip() for cell in row.cells
                    )
                    if row_text.strip():
                        tables_text.append(row_text)

            # Combine all content
            all_content = paragraphs + tables_text
            full_text = "\n".join(all_content)

            # Estimate pages (roughly 500 words per page)
            estimated_pages = max(1, len(full_text.split()) // 500)

            logger.info(f"Extracted {len(paragraphs)} paragraphs, {len(tables_text)} table rows")

            return {
                "text": full_text,
                "pages": estimated_pages,
                "metadata": {
                    "paragraphs": len(paragraphs),
                    "tables": len(doc.tables),
                    "source": "python-docx"
                }
            }

        except Exception as e:
            logger.error(f"Error reading DOCX: {str(e)}")
            raise

    def _extract_txt(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text from plain text file.

        THEORY: TXT Extraction section
        - Simplest extraction
        - Read file directly
        - Apply basic cleaning

        Returns:
            {
                "text": str,
                "metadata": dict
            }
        """
        logger.info(f"Reading TXT: {file_path}")

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()

            # Estimate pages
            estimated_pages = max(1, len(text.split()) // 500)

            logger.info(f"Read {len(text)} characters")

            return {
                "text": text,
                "pages": estimated_pages,
                "metadata": {
                    "source": "plain_text",
                    "encoding": "utf-8"
                }
            }

        except UnicodeDecodeError:
            # Try different encoding
            with open(file_path, 'r', encoding='latin-1') as f:
                text = f.read()

            estimated_pages = max(1, len(text.split()) // 500)

            return {
                "text": text,
                "pages": estimated_pages,
                "metadata": {
                    "source": "plain_text",
                    "encoding": "latin-1"
                }
            }

        except Exception as e:
            logger.error(f"Error reading TXT: {str(e)}")
            raise


# ==============================================================================
# EXAMPLE USAGE & DEMONSTRATION
# ==============================================================================

def demo_document_loader():
    """
    Demonstrates the Document Loader in action.

    Shows:
    1. Creating a sample HR policy document
    2. Loading it with DocumentLoader
    3. Displaying extracted text and metadata

    THEORY CONNECTION:
    This shows the actual data flow from the theory's
    "Workflow A: Document Upload" section
    """

    print("\n" + "="*70)
    print("COMPONENT 1: DOCUMENT LOADER - DEMONSTRATION")
    print("="*70)

    # Create a sample HR policy (this will be used in Phase 1 testing)
    sample_hr_policy = """COMPANY HR POLICY MANUAL 2024
Effective Date: January 1, 2024

SECTION 1: INTRODUCTION
This manual outlines the company's policies and procedures for all employees.

SECTION 2: WORK ENVIRONMENT
Employees are expected to maintain a professional and respectful workplace.

SECTION 3: ANNUAL LEAVE POLICY
Employees are entitled to 20 annual leaves per fiscal year.
These leaves carry over up to 5 days maximum to the next year.
If you don't use carryover leaves by the end of the next year, they are forfeited.
Unused leaves cannot be carried forward beyond one year.

SECTION 4: SICK LEAVE POLICY
Employees are entitled to 10 sick leaves per year.
Sick leaves cannot be carried over to the next year.
Medical certificate is required for leaves exceeding 3 consecutive days.
Sick leaves must be reported to your manager within 2 hours of absence.

SECTION 5: LEAVE APPROVAL PROCESS
Manager approval is required for annual leaves exceeding 5 consecutive days.
Advance notice of at least 7 days is preferred for planned leaves.
Emergency leaves should be communicated as soon as possible.

SECTION 6: WORK-FROM-HOME POLICY
Employees are allowed to work from home twice per week.
Manager approval is required for work-from-home arrangements.
All company data must be secured and protected when working remotely.
"""

    # Save sample policy to a temporary file
    sample_file = "hr_knowledge_chatbot/knowledge_base/sample_hr_policy.txt"
    os.makedirs(os.path.dirname(sample_file), exist_ok=True)

    with open(sample_file, 'w') as f:
        f.write(sample_hr_policy)

    print(f"\n✓ Created sample HR policy at: {sample_file}")

    # Initialize document loader
    print("\n--- Initializing Document Loader ---")
    loader = DocumentLoader(upload_dir="hr_knowledge_chatbot/uploaded_documents")

    # Load the sample document
    print(f"\n--- Loading Document: {sample_file} ---")
    result = loader.load_file(sample_file)

    # Display results
    print(f"\n--- Extraction Results ---")
    print(f"Success: {result['success']}")
    print(f"Document: {result.get('document_name', 'N/A')}")
    print(f"File Type: {result.get('file_type', 'N/A')}")
    print(f"Pages: {result.get('pages', 'N/A')}")
    print(f"Character Count: {len(result.get('text', ''))}")
    print(f"Metadata: {result.get('metadata', {})}")

    # Show first 500 characters of extracted text
    print(f"\n--- Extracted Text Preview (first 500 chars) ---")
    print(result['text'][:500] + "...")

    print("\n" + "="*70)
    print("✓ Document Loader successfully extracted text from HR Policy")
    print("  NEXT: This text will be preprocessed and chunked in Component 2")
    print("="*70)

    return result


if __name__ == "__main__":
    # Run demonstration
    demo_result = demo_document_loader()
