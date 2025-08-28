@echo off
echo.
echo ================================
echo  Patient Surge Management UI Setup
echo ================================
echo.

cd /d "%~dp0"

echo [1/4] Checking Node.js installation...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js 16+ from: https://nodejs.org/
    pause
    exit /b 1
)

echo [2/4] Installing dependencies...
call npm install
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo [3/4] Setup complete! 
echo.
echo [4/4] Starting development server...
echo.
echo ================================
echo  UI will open at: http://localhost:3000
echo  Backend should run at: http://localhost:8000
echo ================================
echo.

call npm start
