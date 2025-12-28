# Fixing Linter Warnings

## Issue: "Import 'streamlit' could not be resolved"

This is a **linter warning**, not an error. Your code will work fine if streamlit is installed.

## Quick Fixes

### Option 1: Install Dependencies (If Not Already Done)
```cmd
pip install -r requirements.txt
```

### Option 2: Select Correct Python Interpreter in VS Code

1. Press `Ctrl + Shift + P` (or `Cmd + Shift + P` on Mac)
2. Type: `Python: Select Interpreter`
3. Choose the interpreter where you installed the packages
   - If using venv: Select `./venv/Scripts/python.exe`
   - If using system Python: Select your system Python

### Option 3: Create Virtual Environment (Recommended)

```cmd
cd D:\Job_prediction
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Then in VS Code:
1. Press `Ctrl + Shift + P`
2. Type: `Python: Select Interpreter`
3. Select: `.\venv\Scripts\python.exe`

### Option 4: Suppress Warning (If Code Works)

The linter configuration files (`pyrightconfig.json` and `.vscode/settings.json`) have been created to:
- Set `reportMissingImports` to "warning" instead of "error"
- Configure the linter to look in the correct locations

## Verify Installation

Check if streamlit is installed:
```cmd
pip list | findstr streamlit
```

Or in Python:
```python
import streamlit
print(streamlit.__version__)
```

## Common Causes

1. **Different Python Environment**: Linter is checking a different Python than where packages are installed
2. **Packages Not Installed**: Dependencies haven't been installed yet
3. **Virtual Environment Not Activated**: VS Code is using system Python instead of venv

## Solution Summary

**If the app runs fine** (`streamlit run app.py` works):
- The warning is harmless
- You can ignore it or configure the linter as shown above

**If the app doesn't run**:
1. Install dependencies: `pip install -r requirements.txt`
2. Select correct Python interpreter in VS Code
3. Restart VS Code

## Files Created

- `pyrightconfig.json` - Configures Pyright/BasedPyright linter
- `.vscode/settings.json` - VS Code Python settings

These files help the linter find your installed packages.

