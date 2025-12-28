# How to Run Job Market Predictor on Windows CMD

## Step-by-Step Instructions

### Step 1: Open Command Prompt
1. Press `Windows + R` to open Run dialog
2. Type `cmd` and press Enter
3. Or search for "Command Prompt" in Start menu

### Step 2: Navigate to Project Directory
```cmd
cd D:\Job_prediction
```

**Note**: Replace `D:\Job_prediction` with your actual project path if different.

### Step 3: Check Python Installation
```cmd
python --version
```
You should see Python 3.10 or higher. If not, install Python from [python.org](https://www.python.org/downloads/)

### Step 4: Create Virtual Environment (Recommended)
```cmd
python -m venv venv
```

### Step 5: Activate Virtual Environment
```cmd
venv\Scripts\activate
```

You should see `(venv)` at the beginning of your command prompt.

### Step 6: Install Dependencies
```cmd
pip install -r requirements.txt
```

This will install all required packages including:
- streamlit
- pandas
- numpy
- scikit-learn
- xgboost
- lightgbm
- plotly
- python-jobspy
- and more...

**Note**: Installation may take 5-10 minutes depending on your internet speed.

### Step 7: Create Required Directories
```cmd
mkdir data
mkdir models
```

Or use the quick start script:
```cmd
python run.py
```

### Step 8: Run the Application
```cmd
streamlit run app.py
```

### Step 9: Access the App
The app will automatically open in your default browser at:
```
http://localhost:8501
```

If it doesn't open automatically, manually navigate to that URL in your browser.

---

## Quick Start (All-in-One)

If you want to do everything in one go:

```cmd
cd D:\Job_prediction
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
mkdir data
mkdir models
streamlit run app.py
```

---

## Alternative: Using the Quick Start Script

```cmd
cd D:\Job_prediction
python run.py
```

This script will:
- Check and install dependencies automatically
- Create necessary directories
- Start the Streamlit app

---

## Troubleshooting

### Issue: "python is not recognized"
**Solution**: 
1. Install Python from [python.org](https://www.python.org/downloads/)
2. Make sure to check "Add Python to PATH" during installation
3. Restart Command Prompt after installation

### Issue: "pip is not recognized"
**Solution**:
```cmd
python -m pip install -r requirements.txt
```

### Issue: "streamlit is not recognized"
**Solution**:
```cmd
pip install streamlit
```

### Issue: "ModuleNotFoundError"
**Solution**:
```cmd
pip install -r requirements.txt
```

### Issue: Port 8501 already in use
**Solution**: 
1. Find and close the process using port 8501, or
2. Run on a different port:
```cmd
streamlit run app.py --server.port 8502
```

### Issue: XGBoost/LightGBM installation fails
**Solution**: These are optional. The app will use fallback models if they're not available.

### Issue: JobSpy installation fails
**Solution**:
```cmd
pip install --upgrade python-jobspy
```

Or install manually:
```cmd
pip install python-jobspy
```

---

## Running in Background

To run the app in the background (so you can use CMD for other things):

1. Open a new Command Prompt window
2. Navigate to project directory
3. Run: `streamlit run app.py`
4. Keep that window open

---

## Stopping the Application

To stop the Streamlit server:
1. Go to the Command Prompt window where it's running
2. Press `Ctrl + C`
3. Confirm by pressing `Y` or `Enter`

---

## Common Commands Reference

```cmd
# Navigate to project
cd D:\Job_prediction

# Activate virtual environment
venv\Scripts\activate

# Deactivate virtual environment (when done)
deactivate

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py

# Run on different port
streamlit run app.py --server.port 8502

# Check installed packages
pip list

# Update a package
pip install --upgrade package_name

# View Streamlit help
streamlit --help
```

---

## First Time Setup Checklist

- [ ] Python 3.10+ installed
- [ ] Navigated to project directory
- [ ] Created virtual environment (optional but recommended)
- [ ] Activated virtual environment
- [ ] Installed dependencies (`pip install -r requirements.txt`)
- [ ] Created `data` and `models` directories
- [ ] Run `streamlit run app.py`
- [ ] App opens in browser at http://localhost:8501

---

## Example Session

Here's what a successful run looks like:

```cmd
D:\>cd Job_prediction

D:\Job_prediction>python -m venv venv
... (creates virtual environment)

D:\Job_prediction>venv\Scripts\activate
(venv) D:\Job_prediction>

(venv) D:\Job_prediction>pip install -r requirements.txt
Collecting streamlit==1.28.0
...
Successfully installed streamlit-1.28.0 ...

(venv) D:\Job_prediction>mkdir data
(venv) D:\Job_prediction>mkdir models

(venv) D:\Job_prediction>streamlit run app.py

  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.100:8501

```

---

## Need Help?

If you encounter any issues:
1. Check that Python 3.10+ is installed
2. Ensure all dependencies are installed
3. Verify you're in the correct directory
4. Check the error messages for specific issues
5. Try running `python run.py` for automatic setup

