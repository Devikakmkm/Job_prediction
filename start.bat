@echo off
REM Windows Batch Script to Start Job Market Predictor
REM Double-click this file to start the app

echo ========================================
echo Job Market Predictor - Starting...
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] Python detected
python --version

echo.
echo [2/4] Checking dependencies...
python -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies... This may take a few minutes.
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
) else (
    echo Dependencies already installed
)

echo.
echo [3/4] Creating directories...
if not exist "data" mkdir data
if not exist "models" mkdir models

echo.
echo [4/4] Starting Streamlit app...
echo.
echo ========================================
echo The app will open in your browser
echo Press Ctrl+C to stop the server
echo ========================================
echo.

streamlit run app.py

pause

