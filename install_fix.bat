@echo off
REM Fix for Python 3.12 distutils error
echo ========================================
echo Fixing Python 3.12 distutils issue
echo ========================================
echo.

REM Check Python version
python --version
echo.

echo [1/3] Upgrading pip, setuptools, and wheel...
python -m pip install --upgrade pip setuptools wheel
if errorlevel 1 (
    echo ERROR: Failed to upgrade pip/setuptools
    pause
    exit /b 1
)

echo.
echo [2/3] Installing setuptools with distutils compatibility...
pip install setuptools>=65.0.0
if errorlevel 1 (
    echo ERROR: Failed to install setuptools
    pause
    exit /b 1
)

echo.
echo [3/3] Installing project requirements...
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo ERROR: Some packages failed to install
    echo Trying alternative installation method with latest compatible versions...
    echo.
    pip install --upgrade pip setuptools wheel
    pip install streamlit pandas "numpy>=1.26.0" scikit-learn plotly python-jobspy requests beautifulsoup4 seaborn matplotlib joblib python-dotenv lxml openpyxl statsmodels
)

echo.
echo ========================================
echo Installation complete!
echo ========================================
pause

