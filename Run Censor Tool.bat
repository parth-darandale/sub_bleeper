@echo off
REM Subtitle Censor Tool - Windows Launcher
REM Just double-click this file to run the program!

echo.
echo ========================================
echo   🎬 Subtitle Censor Tool
echo ========================================
echo.
echo Checking for Python...

python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo ❌ ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python from: https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo ✅ Python found!
echo.
echo Checking for profanity_dict.json...

if not exist "profanity_dict.json" (
    echo.
    echo ❌ ERROR: profanity_dict.json not found!
    echo.
    echo Make sure this file is in the same folder as the program.
    echo.
    pause
    exit /b 1
)

echo ✅ Dictionary found!
echo.
echo Starting GUI...
echo.

python subtitle_censor_gui.py

if errorlevel 1 (
    echo.
    echo ❌ Error running program
    echo.
    pause
)

exit /b 0
