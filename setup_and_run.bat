@echo off
setlocal enabledelayedexpansion

echo ========================================
echo   Sports Tracking Pipeline Setup
echo ========================================
echo.

REM Check Python installation
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python not found. Please install Python 3.8+
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✓ Python %PYTHON_VERSION% found
echo.

REM Create virtual environment
echo [2/5] Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment already exists
)
echo.

REM Activate virtual environment
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat
echo ✓ Virtual environment activated
echo.

REM Install dependencies
echo [4/5] Installing dependencies...
pip install --upgrade pip setuptools wheel >nul 2>&1
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)
echo ✓ Dependencies installed successfully
echo.

REM Create directories
echo [5/5] Creating project directories...
if not exist "sample_videos" mkdir sample_videos
if not exist "outputs" mkdir outputs
if not exist "logs" mkdir logs
echo ✓ Directories created
echo.

echo ========================================
echo ✓ Setup Complete!
echo ========================================
echo.

echo Next steps:
echo.
echo 1. Place your sports video in: sample_videos\input.mp4
echo    Or update config.py with your video path
echo.
echo 2. Option A - Run CLI:
echo    python main.py --input sample_videos\input.mp4 --output outputs\tracked.mp4
echo.
echo 3. Option B - Run Web Dashboard (Recommended):
echo    streamlit run app.py
echo.
echo 4. View results:
echo    outputs\tracked_output.mp4 (video with tracking)
echo.
echo ========================================
echo For more options, run:
echo python main.py --help
echo ========================================
echo.

pause
