# 🚀 Complete Beginner's Guide to Setup & Run the Chatbot

**For people who have NEVER used Python, Terminal, or GitHub before.**

---

## 📖 Table of Contents
1. [What You'll Need](#what-youll-need)
2. [Step 1: Clone the Repository](#step-1-clone-the-repository)
3. [Step 2: Install Python](#step-2-install-python)
4. [Step 3: Setup Virtual Environment](#step-3-setup-virtual-environment)
5. [Step 4: Install Dependencies](#step-4-install-dependencies)
6. [Step 5: Run Evaluation](#step-5-run-evaluation)
7. [Troubleshooting](#troubleshooting)

---

## 🛠️ What You'll Need

### Time Required
- **First time setup:** 15-30 minutes
- **Running evaluation:** 2-5 minutes
- **Running full chatbot:** 10-15 minutes

### What You'll Install
1. **Git** - Version control (to download the code)
2. **Python 3.10+** - Programming language
3. **Dependencies** - Libraries the chatbot needs

### What You Already Have
- Mac computer with Terminal
- Internet connection
- GitHub account (DBORA28)

---

## Step 1: Clone the Repository

**What this does:** Downloads all chatbot files to your computer

### On Mac:

#### 1.1 Open Terminal
Press: `Cmd + Space` → Type `terminal` → Press Enter

You should see something like:
```
YourName@YourMac ~ %
```

#### 1.2 Navigate to Desktop (or any folder)
```bash
cd ~/Desktop
```

This moves you to Desktop in Terminal.

#### 1.3 Clone the Repository
```bash
git clone git@github.com:DBORA28/chatbot.git
```

**What to expect:**
```
Cloning into 'chatbot'...
remote: Enumerating objects: 123, done.
remote: Counting objects: 100% (123/123), done.
remote: Compressing objects: 100% (89/89), done.
Receiving objects: 100% (123/123), 2.5 MiB | 1.5 MiB/s, done.
✓ Done!
```

#### 1.4 Enter the Project Folder
```bash
cd chatbot
```

You should now see `$ chatbot % ` in Terminal

**Verify files downloaded:**
```bash
ls
```

You should see files like: `README.md`, `app.py`, `backend/`, etc.

---

## Step 2: Install Python

**What this does:** Installs the Python programming language

### Check if Python is Already Installed

```bash
python3 --version
```

**If you see:** `Python 3.10.x` or higher → **Skip to Step 3** ✓

**If you see:** 
- "command not found"
- Python 3.9 or lower

Then continue below.

### Install Python on Mac

**Option A: Using Homebrew (Recommended)**

#### 2.1 Install Homebrew (if not installed)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

This downloads and installs Homebrew (a package manager for Mac)

**Expected output:**
```
==> Installation successful!
```

#### 2.2 Install Python
```bash
brew install python@3.10
```

Wait for it to finish (5-10 minutes)

#### 2.3 Verify Installation
```bash
python3 --version
```

Should show: `Python 3.10.x` or higher ✓

---

## Step 3: Setup Virtual Environment

**What this does:** Creates an isolated Python workspace (like a folder just for this project)

### 3.1 Create Virtual Environment

You should still be in the `chatbot` folder. Run:

```bash
python3 -m venv venv
```

**What to expect:** Creates a `venv` folder (might take 30-60 seconds)

### 3.2 Activate Virtual Environment

```bash
source venv/bin/activate
```

**How to know it worked:** Your Terminal should change from:
```
YourName@YourMac chatbot %
```

To:
```
(venv) YourName@YourMac chatbot %
```

Notice the `(venv)` at the start - that means it's activated ✓

**Important:** Keep this terminal window open. Every time you work on the project, run this command to activate the environment.

---

## Step 4: Install Dependencies

**What this does:** Downloads all the Python libraries the chatbot needs

### 4.1 Upgrade pip (Python package manager)

```bash
pip install --upgrade pip
```

### 4.2 Install All Dependencies

```bash
pip install fastapi uvicorn streamlit sentence-transformers chromadb requests pdfplumber python-docx
```

**What to expect:**
- Takes 3-10 minutes
- Shows downloading progress
- Multiple packages being installed

**Expected output at end:**
```
Successfully installed ... (list of packages)
✓ Done!
```

---

## Step 5: Run Evaluation

### 5.1 Quick Evaluation (Recommended First Run)

Still in Terminal (with `(venv)` activated), run:

```bash
python run_evaluation.py --mode demo
```

**What happens:**
1. Chatbot loads all components
2. Runs 5 test cases
3. Checks for hallucinations
4. Shows grounding scores
5. Saves report to `evaluation_report.json`

**Expected output:**
```
================================================================================
CHATBOT EVALUATION REPORT
================================================================================
Timestamp: 2024-11-30T...

RESULTS:
  Total Tests: 5
  Passed: 5 | Failed: 0
  Pass Rate: 100%

HALLUCINATION ANALYSIS:
  Hallucination Rate: 0%

GROUNDING QUALITY:
  Average Grounding Score: 0.90

RECOMMENDATIONS:
  ✓ Evaluation results are good. Continue monitoring.
================================================================================
```

### 5.2 View the Results

```bash
cat evaluation_report.json
```

Or open it in a text editor:
```bash
open evaluation_report.json
```

### 5.3 Full Evaluation with LLM (Optional - takes longer)

**Prerequisites:** Need Ollama installed (optional)

```bash
# Terminal 1: Start Ollama
ollama serve

# Terminal 2 (new Terminal window): 
cd chatbot
source venv/bin/activate
python run_evaluation.py --mode full
```

---

## 🎓 Next Steps

### A. Run the FastAPI Backend Server

```bash
# In Terminal (with venv activated):
uvicorn app:app --reload --port 8000
```

Then visit: `http://localhost:8000/docs`

You'll see interactive API documentation ✓

### B. Run the Streamlit UI (Optional)

```bash
# In a NEW Terminal window:
cd ~/Desktop/chatbot
source venv/bin/activate
streamlit run streamlit_app.py
```

Then visit: `http://localhost:8501`

You'll see the chatbot interface ✓

---

## 🆘 Troubleshooting

### "command not found: python3"
**Solution:**
```bash
# Install Homebrew first
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Then install Python
brew install python@3.10
```

### "No module named 'sentence_transformers'"
**Solution:** Make sure venv is activated
```bash
# Check you see (venv) at start of terminal line
# If not, run:
source venv/bin/activate

# Then install again:
pip install sentence-transformers
```

### "git: command not found"
**Solution:** Git is needed to clone the repo
```bash
brew install git
```

Then re-run the clone command from Step 1.

### "Cannot connect to Ollama"
**Solution:** This is optional. The evaluation works without Ollama.
- If you want to use Ollama: https://ollama.ai/
- If not, just use `--mode demo` ✓

### "Permission denied"
**Solution:** Make sure you're in the chatbot folder
```bash
cd ~/Desktop/chatbot  # or wherever you cloned it
```

### "pip: command not found"
**Solution:**
```bash
python3 -m pip install --upgrade pip
```

---

## 📝 Useful Terminal Commands

### Navigate Folders
```bash
cd ~/Desktop/chatbot        # Go to chatbot folder
cd ..                       # Go up one folder
pwd                         # Show current folder
ls                          # List files in folder
```

### Python & Virtual Environment
```bash
source venv/bin/activate    # Activate virtual environment
deactivate                  # Deactivate virtual environment
python --version            # Check Python version
pip list                    # List installed packages
```

### View Files
```bash
cat filename.py             # View file contents
open filename               # Open file in default app
```

---

## ✅ Verification Checklist

After setup, verify everything works:

```bash
# 1. Python installed?
python3 --version          # Should show 3.10+

# 2. Virtual environment activated?
# Should see (venv) at start of terminal

# 3. Dependencies installed?
pip list | grep streamlit  # Should show streamlit

# 4. Can run evaluation?
cd ~/Desktop/chatbot
source venv/bin/activate
python run_evaluation.py --mode demo  # Should complete successfully

# 5. Results file created?
ls evaluation_report.json   # Should exist
```

If all 5 checks pass ✓ → You're ready to go!

---

## 🎯 Common Questions

**Q: Do I need to run setup every time?**
A: No! Only first time. Next time, just:
```bash
cd ~/Desktop/chatbot
source venv/bin/activate
python run_evaluation.py --mode demo
```

**Q: Can I delete the venv folder?**
A: No! It contains all your installed packages. Keep it.

**Q: Can I move the chatbot folder?**
A: Yes, but after moving, you need to recreate the venv:
```bash
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn streamlit sentence-transformers chromadb requests pdfplumber python-docx
```

**Q: How do I stop the server?**
A: Press `Ctrl + C` in Terminal

**Q: Can I use Windows/Linux?**
A: Yes! Similar steps, but:
- Windows: Use `venv\Scripts\activate` instead of `source venv/bin/activate`
- Linux: Use `python3` instead of `python`

---

## 📚 Learn More

- **Python:** https://www.python.org/
- **Git:** https://git-scm.com/
- **Terminal:** https://support.apple.com/guide/terminal/
- **Homebrew:** https://brew.sh/

---

## 🎉 You're All Set!

Congratulations! You've successfully set up the HR Knowledge Chatbot.

### What You Can Do Now:

✓ Run evaluations and get hallucination detection  
✓ See grounding quality scores  
✓ Upload HR documents  
✓ Ask HR policy questions  
✓ Deploy the chatbot  

### Next Step:
Read the [QUICKSTART.md](QUICKSTART.md) or [EVALUATION_GUIDE.md](EVALUATION_GUIDE.md) for more details.

---

**Need Help?** Check the troubleshooting section above or look at the [README.md](README.md)

**Happy Chatting! 🤖**
