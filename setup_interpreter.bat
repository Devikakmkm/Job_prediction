@echo off
REM Script to help set up Python interpreter for VS Code
echo ========================================
echo Python Interpreter Setup Helper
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

echo [1/3] Python detected:
python --version
echo.

REM Check if venv exists
if exist "venv\Scripts\python.exe" (
    echo [2/3] Virtual environment found
    echo Path: %CD%\venv\Scripts\python.exe
) else (
    echo [2/3] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created!
)

echo.
echo [3/3] Python Interpreter Information:
echo.
echo For VS Code:
echo 1. Press Ctrl+Shift+P
echo 2. Type: Python: Select Interpreter
echo 3. Select: .\venv\Scripts\python.exe
echo.
echo Or use this path:
echo %CD%\venv\Scripts\python.exe
echo.
echo ========================================
echo Next Steps:
echo ========================================
echo 1. Open VS Code in this folder
echo 2. Press Ctrl+Shift+P
echo 3. Type: Python: Select Interpreter
echo 4. Choose: .\venv\Scripts\python.exe
echo.
echo Then install packages:
echo   venv\Scripts\activate
echo   pip install -r requirements.txt
echo.
pause

