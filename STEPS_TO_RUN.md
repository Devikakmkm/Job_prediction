# Step-by-Step Guide to Run Job Market Predictor

## 📋 Prerequisites Checklist

Before starting, make sure you have:
- [ ] Python 3.10 or higher installed
- [ ] Internet connection (for downloading packages and job data)
- [ ] Windows/Linux/Mac computer

---

## 🚀 Complete Setup & Run Steps

### Step 1: Open Command Prompt/Terminal

**Windows:**
- Press `Windows + R`
- Type `cmd` and press Enter
- Or search "Command Prompt" in Start menu

**Linux/Mac:**
- Open Terminal application

---

### Step 2: Navigate to Project Folder

```cmd
cd D:\Job_prediction
```

**Note:** Replace `D:\Job_prediction` with your actual project path if different.

**Verify you're in the right folder:**
```cmd
dir
```
You should see files like `app.py`, `requirements.txt`, etc.

---

### Step 3: Check Python Installation

```cmd
python --version
```

**Expected output:** `Python 3.10.x` or higher

**If Python is not found:**
1. Download Python from [python.org](https://www.python.org/downloads/)
2. During installation, check "Add Python to PATH"
3. Restart Command Prompt
4. Try `python --version` again

---

### Step 4: Create Virtual Environment (Recommended)

```cmd
python -m venv venv
```

This creates a folder called `venv` in your project directory.

**Wait for it to complete** (takes 10-30 seconds)

---

### Step 5: Activate Virtual Environment

**Windows:**
```cmd
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

**You should see `(venv)` at the beginning of your command prompt:**
```
(venv) D:\Job_prediction>
```

---

### Step 6: Install Dependencies

```cmd
pip install -r requirements.txt
```

**This will install:**
- streamlit
- pandas
- numpy
- scikit-learn
- xgboost
- lightgbm
- plotly
- python-jobspy
- and more...

**⏱️ This takes 5-10 minutes** depending on your internet speed.

**You'll see output like:**
```
Collecting streamlit==1.28.0
  Downloading streamlit-1.28.0-py3-none-any.whl
...
Successfully installed streamlit-1.28.0 ...
```

**Wait until you see "Successfully installed" messages.**

---

### Step 7: Create Required Directories

```cmd
mkdir data
mkdir models
```

**Or if directories already exist, that's fine - no error will occur.**

---

### Step 8: Run the Application

```cmd
streamlit run app.py
```

**You should see output like:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.100:8501
```

---

### Step 9: Open in Browser

**The app should automatically open in your default browser.**

**If it doesn't:**
1. Open your web browser
2. Go to: `http://localhost:8501`

---

### Step 10: Use the App! 🎉

1. **Enter a job query** in the sidebar:
   - Format: `"Data Scientist, Bangalore"`
   - Or enter role and location separately

2. **Select platforms** (LinkedIn, Indeed, Glassdoor, Naukri)

3. **Set max results** per platform (10-50)

4. **Click "🔍 Search Jobs"**

5. **Wait for data collection** (30 seconds - 2 minutes)

6. **View predictions and insights!**

---

## 🎯 Quick Method (All-in-One)

If you want to do everything at once:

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

## 🚀 Even Quicker: Use Helper Scripts

### Option 1: Python Script
```cmd
cd D:\Job_prediction
python run.py
```

This script automatically:
- Checks Python version
- Installs dependencies
- Creates directories
- Starts the app

### Option 2: Batch File (Windows Only)
Double-click `start.bat` in the project folder

---

## 🛑 How to Stop the App

When you're done:
1. Go back to the Command Prompt window
2. Press `Ctrl + C`
3. Press `Y` or `Enter` to confirm

---

## ✅ Verification Checklist

After running, verify everything works:

- [ ] Command Prompt shows `(venv)` prefix
- [ ] Browser opens automatically at `http://localhost:8501`
- [ ] App interface loads without errors
- [ ] You can enter a job search query
- [ ] Search button works

---

## 🔧 Troubleshooting

### Problem: "python is not recognized"
**Solution:**
- Install Python from [python.org](https://www.python.org/downloads/)
- Make sure to check "Add Python to PATH" during installation
- Restart Command Prompt

### Problem: "pip is not recognized"
**Solution:**
```cmd
python -m pip install -r requirements.txt
```

### Problem: "streamlit is not recognized"
**Solution:**
```cmd
pip install streamlit
```

### Problem: Port 8501 already in use
**Solution:**
```cmd
streamlit run app.py --server.port 8502
```
Then go to `http://localhost:8502`

### Problem: Packages installation fails
**Solution:**
```cmd
pip install --upgrade pip
pip install -r requirements.txt
```

### Problem: "ModuleNotFoundError"
**Solution:**
1. Make sure virtual environment is activated (see `(venv)` prefix)
2. Reinstall packages: `pip install -r requirements.txt`

### Problem: App doesn't open in browser
**Solution:**
1. Manually open browser
2. Go to: `http://localhost:8501`
3. Check if the URL shows in Command Prompt output

---

## 📝 Complete Example Session

Here's what a successful run looks like:

```cmd
D:\>cd Job_prediction

D:\Job_prediction>python --version
Python 3.11.5

D:\Job_prediction>python -m venv venv
... (creates venv)

D:\Job_prediction>venv\Scripts\activate
(venv) D:\Job_prediction>

(venv) D:\Job_prediction>pip install -r requirements.txt
Collecting streamlit==1.28.0
...
Successfully installed streamlit-1.28.0 pandas-2.1.1 ...

(venv) D:\Job_prediction>mkdir data
(venv) D:\Job_prediction>mkdir models

(venv) D:\Job_prediction>streamlit run app.py

  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.100:8501

```

---

## 🎓 Next Steps After Running

1. **Try different job searches:**
   - "Software Engineer, Mumbai"
   - "Data Analyst, Delhi"
   - "Machine Learning Engineer, Bangalore"

2. **Explore features:**
   - View market saturation
   - Check salary trends
   - Analyze skills demand
   - See top companies

3. **Export data:**
   - Click export buttons to download Excel files

---

## 📚 Additional Resources

- `RUN_WINDOWS.md` - Detailed Windows CMD guide
- `QUICKSTART.md` - Quick reference
- `README.md` - Full project documentation
- `FIX_LINTER.md` - Fix VS Code linter issues

---

## 💡 Tips

1. **Keep Command Prompt open** while using the app
2. **First run takes longer** (downloading packages)
3. **Subsequent runs are faster** (packages already installed)
4. **Use virtual environment** to avoid conflicts with other projects
5. **Check internet connection** for job data collection

---

## 🎉 Success!

If you see the Streamlit app running in your browser, you're all set! 

Start searching for jobs and exploring the predictions! 🚀

