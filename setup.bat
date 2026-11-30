@echo off
REM ##########################################################################
REM HR KNOWLEDGE CHATBOT - AUTOMATED SETUP SCRIPT FOR WINDOWS
REM
REM This script automates the entire setup process for beginners on Windows
REM Just run: setup.bat
REM
REM ##########################################################################

setlocal enabledelayedexpansion
color 0A

echo.
echo ══════════════════════════════════════════════════════════════════════
echo.
echo         [92m🤖 HR KNOWLEDGE CHATBOT - AUTOMATED SETUP (WINDOWS)[0m
echo.
echo ══════════════════════════════════════════════════════════════════════
echo.

REM ##########################################################################
REM STEP 1: Check Python
REM ##########################################################################

echo [94mStep 1: Checking Python Installation[0m
echo ──────────────────────────────────────────────────────────────────────

python --version >nul 2>&1
if errorlevel 1 (
    echo [91m✗ Python not found![0m
    echo.
    echo Please install Python 3.10 or higher from: https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation!
    echo.
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [92m✓ Python %PYTHON_VERSION% found[0m
echo.

REM ##########################################################################
REM STEP 2: Create Virtual Environment
REM ##########################################################################

echo [94mStep 2: Creating Virtual Environment[0m
echo ──────────────────────────────────────────────────────────────────────

if exist venv (
    echo Virtual environment already exists, skipping...
) else (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [91m✗ Failed to create virtual environment[0m
        pause
        exit /b 1
    )
    echo [92m✓ Virtual environment created[0m
)
echo.

REM ##########################################################################
REM STEP 3: Activate Virtual Environment
REM ##########################################################################

echo [94mStep 3: Activating Virtual Environment[0m
echo ──────────────────────────────────────────────────────────────────────

call venv\Scripts\activate.bat
echo [92m✓ Virtual environment activated[0m
echo.

REM ##########################################################################
REM STEP 4: Upgrade pip
REM ##########################################################################

echo [94mStep 4: Upgrading pip[0m
echo ──────────────────────────────────────────────────────────────────────

python -m pip install --upgrade pip >nul 2>&1
echo [92m✓ pip upgraded[0m
echo.

REM ##########################################################################
REM STEP 5: Install Dependencies
REM ##########################################################################

echo [94mStep 5: Installing Dependencies[0m
echo ──────────────────────────────────────────────────────────────────────

set PACKAGES=fastapi uvicorn streamlit sentence-transformers chromadb requests pdfplumber python-docx

echo Installing packages: %PACKAGES%
echo This may take 5-10 minutes...
echo.

for %%i in (%PACKAGES%) do (
    echo Installing %%i...
    pip install %%i >nul 2>&1
    if errorlevel 1 (
        echo [91m✗ Failed to install %%i[0m
        pause
        exit /b 1
    )
)

echo.
echo [92m✓ All dependencies installed[0m
echo.

REM ##########################################################################
REM STEP 6: Verify Installation
REM ##########################################################################

echo [94mStep 6: Verifying Installation[0m
echo ──────────────────────────────────────────────────────────────────────

set VERIFY_PACKAGES=streamlit sentence_transformers chromadb fastapi

for %%i in (%VERIFY_PACKAGES%) do (
    python -c "import %%i" >nul 2>&1
    if !errorlevel! equ 0 (
        echo [92m✓ %%i[0m
    ) else (
        echo [91m✗ %%i[0m
    )
)

echo.

REM ##########################################################################
REM SUCCESS
REM ##########################################################################

echo ══════════════════════════════════════════════════════════════════════
echo.
echo         [92m✓ SETUP COMPLETE![0m
echo.
echo ══════════════════════════════════════════════════════════════════════
echo.

echo Next steps:
echo.
echo [93m1. Run evaluation (demo mode):[0m
echo    python run_evaluation.py --mode demo
echo.
echo [93m2. Run FastAPI backend:[0m
echo    python -m uvicorn app:app --reload --port 8000
echo.
echo [93m3. Run Streamlit UI:[0m
echo    streamlit run streamlit_app.py
echo.
echo [93mFor detailed instructions, see:[0m
echo    - BEGINNER_SETUP_GUIDE.md (step-by-step guide)
echo    - QUICKSTART.md (quick reference)
echo    - EVALUATION_GUIDE.md (evaluation details)
echo.
echo Virtual environment is activated. Happy chatting! 🤖
echo.

pause
