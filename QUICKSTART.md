# Quick Start Guide

## 🚀 Get Started - Choose Your Method

### Method 1: Automated Script (Easiest) ⭐
```cmd
cd D:\Job_prediction
python run.py
```
This does everything automatically!

### Method 2: Step-by-Step (Recommended for Learning)
See `STEPS_TO_RUN.md` for detailed step-by-step instructions.

### Method 3: Quick Commands
```cmd
cd D:\Job_prediction
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
mkdir data models
streamlit run app.py
```

---

## 📋 Quick Reference - 3 Main Steps

### For Windows CMD (Command Prompt):

#### Method 1: Quick Start Script (Easiest)
```cmd
cd D:\Job_prediction
python run.py
```

#### Method 2: Manual Steps
```cmd
cd D:\Job_prediction
pip install -r requirements.txt
mkdir data
mkdir models
streamlit run app.py
```

#### Method 3: Double-Click (Windows Only)
- Double-click `start.bat` file
- The app will start automatically

### For Linux/Mac Terminal:

#### Method 1: Quick Start Script
```bash
cd /path/to/Job_prediction
python run.py
```

#### Method 2: Manual Steps
```bash
cd /path/to/Job_prediction
pip install -r requirements.txt
mkdir -p data models
streamlit run app.py
```

### Step 3: Use the App
1. Open your browser to `http://localhost:8501`
2. Enter a job query like: **"Data Scientist, Bangalore"**
3. Select platforms (LinkedIn, Indeed, Glassdoor, Naukri)
4. Click **"Search Jobs"**
5. View predictions and insights!

## 📊 Example Queries

- `Data Scientist, Bangalore`
- `Software Engineer, Mumbai`
- `Machine Learning Engineer, Delhi`
- `Product Manager, Hyderabad`

## 🎯 What You'll Get

1. **Market Saturation**: "82% saturation | Apply NOW to 17 roles before 40% drop"
2. **Skills Heatmap**: Python↑↑ | R↓↓ | Tableau↓
3. **Salary Trends**: ₹18L → ₹16L (-11%)
4. **Top Companies**: List of companies actively hiring
5. **Export Options**: Download data as Excel

## ⚙️ Configuration

Edit `config.py` to customize:
- Supported locations
- Platform settings
- Database paths
- ML model settings

## 🐛 Troubleshooting

**No jobs found?**
- Try different search terms
- Check platform availability in your region
- Some platforms may require specific country codes

**Import errors?**
- Ensure Python 3.10+ is installed
- Run: `pip install --upgrade -r requirements.txt`

**Rate limiting?**
- Add delays between requests
- Use proxies (configure in JobSpy)

## 📚 More Information

- See `README.md` for detailed documentation
- See `DEPLOYMENT.md` for deployment instructions

