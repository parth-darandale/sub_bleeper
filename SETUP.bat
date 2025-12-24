@echo off
REM ============================================================
REM  Subtitle Censor Tool - Dependency Installer
REM  Just double-click to check and install required libraries
REM ============================================================

cls
echo.
echo ╔════════════════════════════════════════════════════════╗
echo ║                                                        ║
echo ║    🎬 Subtitle Censor Tool - Setup                    ║
echo ║                                                        ║
echo ║    Checking and installing dependencies...            ║
echo ║                                                        ║
echo ╚════════════════════════════════════════════════════════╝
echo.

REM Check Python version
echo Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python is not installed or not in PATH!
    echo.
    echo Please install Python 3.11+ from: https://www.python.org
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✅ Found Python: %PYTHON_VERSION%
echo.

REM Check and install tkinter
echo Checking tkinter...
python -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Installing tkinter...
    python -m pip install tk >nul 2>&1
    if errorlevel 1 (
        echo ❌ Failed to install tkinter
        echo Run manually: python -m pip install tk
        pause
        exit /b 1
    )
    echo ✅ tkinter installed!
) else (
    echo ✅ tkinter already installed!
)
echo.

echo.
echo ============================================================
echo ✅ All dependencies installed!
echo ============================================================
echo.
echo You can now run the tool by double-clicking: run.bat
echo.
pause
