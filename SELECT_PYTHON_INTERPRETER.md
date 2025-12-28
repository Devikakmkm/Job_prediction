# How to Select Python Interpreter in VS Code

## Quick Method (Recommended)

### Step 1: Open Command Palette
- Press `Ctrl + Shift + P` (Windows/Linux)
- Or `Cmd + Shift + P` (Mac)

### Step 2: Select Interpreter
- Type: `Python: Select Interpreter`
- Press Enter

### Step 3: Choose Your Python
You'll see a list of available Python interpreters. Choose one:

**If you have a virtual environment:**
- Look for: `.\venv\Scripts\python.exe` (Windows)
- Or: `./venv/bin/python` (Linux/Mac)

**If using system Python:**
- Look for: `Python 3.10.x` or `Python 3.11.x` etc.
- Usually shows the version number

**If you don't see your Python:**
- Click "Enter interpreter path..."
- Browse to your Python executable

---

## Visual Method

### Method 1: Status Bar
1. Look at the **bottom-right** of VS Code
2. You'll see the Python version (e.g., "Python 3.10.0")
3. **Click on it**
4. Select the interpreter from the list

### Method 2: Settings
1. Press `Ctrl + ,` to open Settings
2. Search for: `python.defaultInterpreterPath`
3. Set it to your Python path:
   - Windows: `D:\Job_prediction\venv\Scripts\python.exe`
   - Linux/Mac: `./venv/bin/python`

---

## For This Project

### Option 1: Use Virtual Environment (Recommended)

1. **Create venv** (if not exists):
   ```cmd
   cd D:\Job_prediction
   python -m venv venv
   ```

2. **Activate venv**:
   ```cmd
   venv\Scripts\activate
   ```

3. **Install packages**:
   ```cmd
   pip install -r requirements.txt
   ```

4. **In VS Code**:
   - Press `Ctrl + Shift + P`
   - Type: `Python: Select Interpreter`
   - Select: `.\venv\Scripts\python.exe`

### Option 2: Use System Python

1. **Find your Python path**:
   ```cmd
   where python
   ```
   This shows: `C:\Python3XX\python.exe` or similar

2. **In VS Code**:
   - Press `Ctrl + Shift + P`
   - Type: `Python: Select Interpreter`
   - Select the Python version shown
   - Or click "Enter interpreter path..." and paste the path

---

## Verify It's Working

### Check 1: Status Bar
- Bottom-right should show the selected Python version
- Should NOT show "Select Python Interpreter"

### Check 2: Terminal
1. Open terminal in VS Code (`Ctrl + `` ` ``)
2. Run: `python --version`
3. Should match the interpreter you selected

### Check 3: Import Test
Create a test file or run in terminal:
```python
import streamlit
print("✅ Streamlit found!")
print(f"Version: {streamlit.__version__}")
```

If this works, your interpreter is correct!

---

## Troubleshooting

### Problem: "No Python interpreter is selected"
**Solution:**
1. Press `Ctrl + Shift + P`
2. Type: `Python: Select Interpreter`
3. Choose any Python from the list

### Problem: "Python extension not installed"
**Solution:**
1. Press `Ctrl + Shift + X` (Extensions)
2. Search: "Python"
3. Install the official "Python" extension by Microsoft

### Problem: "Can't find my Python"
**Solution:**
1. Find Python path:
   - Windows: `where python` in CMD
   - Linux/Mac: `which python` in terminal
2. In VS Code:
   - `Ctrl + Shift + P`
   - `Python: Select Interpreter`
   - `Enter interpreter path...`
   - Paste the path

### Problem: "Linter still shows errors"
**Solution:**
1. Make sure packages are installed in the selected interpreter:
   ```cmd
   python -m pip install -r requirements.txt
   ```
2. Restart VS Code
3. Reload window: `Ctrl + Shift + P` → `Developer: Reload Window`

---

## Quick Checklist

- [ ] Python extension installed in VS Code
- [ ] Python interpreter selected (check bottom-right status bar)
- [ ] Virtual environment created (optional but recommended)
- [ ] Packages installed: `pip install -r requirements.txt`
- [ ] VS Code restarted (if needed)
- [ ] Test import works: `python -c "import streamlit"`

---

## Current Project Setup

For this project (`D:\Job_prediction`), the recommended setup is:

1. **Create venv**:
   ```cmd
   cd D:\Job_prediction
   python -m venv venv
   ```

2. **Activate and install**:
   ```cmd
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Select in VS Code**:
   - `Ctrl + Shift + P`
   - `Python: Select Interpreter`
   - Choose: `.\venv\Scripts\python.exe`

4. **Verify**:
   - Status bar shows Python version
   - No linter errors (or only warnings)
   - `streamlit run app.py` works

---

## Still Having Issues?

1. **Check Python is installed**:
   ```cmd
   python --version
   ```

2. **Check VS Code Python extension**:
   - Should be installed and enabled

3. **Check workspace settings**:
   - `.vscode/settings.json` should exist (already created)
   - Should point to correct Python path

4. **Restart VS Code completely**

5. **Check terminal Python matches selected interpreter**:
   ```cmd
   python --version
   ```
   Should match what's shown in status bar

