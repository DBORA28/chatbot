#!/bin/bash

##############################################################################
# HR KNOWLEDGE CHATBOT - AUTOMATED SETUP SCRIPT
#
# This script automates the entire setup process for beginners
# Just run: bash setup.sh
#
##############################################################################

echo ""
echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║                                                                      ║"
echo "║         🤖 HR KNOWLEDGE CHATBOT - AUTOMATED SETUP                    ║"
echo "║                                                                      ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo ""

# Color codes
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

##############################################################################
# STEP 1: Check Python
##############################################################################

echo -e "${BLUE}Step 1: Checking Python Installation${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python3 not found!${NC}"
    echo ""
    echo "Please install Python 3.10 or higher:"
    echo "  brew install python@3.10"
    echo ""
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✓ Python ${PYTHON_VERSION} found${NC}"
echo ""

##############################################################################
# STEP 2: Create Virtual Environment
##############################################################################

echo -e "${BLUE}Step 2: Creating Virtual Environment${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -d "venv" ]; then
    echo "Virtual environment already exists, skipping..."
else
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi
echo ""

##############################################################################
# STEP 3: Activate Virtual Environment
##############################################################################

echo -e "${BLUE}Step 3: Activating Virtual Environment${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

##############################################################################
# STEP 4: Upgrade pip
##############################################################################

echo -e "${BLUE}Step 4: Upgrading pip${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

pip install --upgrade pip > /dev/null 2>&1
echo -e "${GREEN}✓ pip upgraded${NC}"
echo ""

##############################################################################
# STEP 5: Install Dependencies
##############################################################################

echo -e "${BLUE}Step 5: Installing Dependencies${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

PACKAGES=(
    "fastapi"
    "uvicorn"
    "streamlit"
    "sentence-transformers"
    "chromadb"
    "requests"
    "pdfplumber"
    "python-docx"
)

echo "Installing packages: ${PACKAGES[@]}"
echo "This may take 5-10 minutes..."
echo ""

for package in "${PACKAGES[@]}"; do
    echo -n "Installing $package... "
    if pip install "$package" > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC}"
    else
        echo -e "${RED}✗${NC}"
        echo -e "${RED}Failed to install $package${NC}"
        exit 1
    fi
done

echo ""
echo -e "${GREEN}✓ All dependencies installed${NC}"
echo ""

##############################################################################
# STEP 6: Verify Installation
##############################################################################

echo -e "${BLUE}Step 6: Verifying Installation${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

VERIFY_PACKAGES=("streamlit" "sentence_transformers" "chromadb" "fastapi")

for package in "${VERIFY_PACKAGES[@]}"; do
    if python3 -c "import ${package}" 2>/dev/null; then
        echo -e "${GREEN}✓ ${package}${NC}"
    else
        echo -e "${RED}✗ ${package}${NC}"
    fi
done

echo ""

##############################################################################
# SUCCESS
##############################################################################

echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║                                                                      ║"
echo -e "║         ${GREEN}✓ SETUP COMPLETE!${NC}                                   ║"
echo "║                                                                      ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo ""

echo "Next steps:"
echo ""
echo -e "${YELLOW}1. Run evaluation (demo mode):${NC}"
echo "   python run_evaluation.py --mode demo"
echo ""
echo -e "${YELLOW}2. Run FastAPI backend:${NC}"
echo "   uvicorn app:app --reload --port 8000"
echo ""
echo -e "${YELLOW}3. Run Streamlit UI:${NC}"
echo "   streamlit run streamlit_app.py"
echo ""
echo -e "${YELLOW}For detailed instructions, see:${NC}"
echo "   • BEGINNER_SETUP_GUIDE.md (step-by-step guide)"
echo "   • QUICKSTART.md (quick reference)"
echo "   • EVALUATION_GUIDE.md (evaluation details)"
echo ""
echo "Virtual environment is activated. Happy chatting! 🤖"
echo ""
