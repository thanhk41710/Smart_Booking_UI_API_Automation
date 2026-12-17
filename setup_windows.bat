@echo off
cd /d "%~dp0"
echo [1/4] Checking Python...
py --version
if errorlevel 1 (
  echo Python Launcher was not found. Install Python and enable Add Python to PATH.
  pause
  exit /b 1
)
echo [2/4] Creating virtual environment...
if not exist ".venv\Scripts\python.exe" py -m venv .venv
echo [3/4] Installing Python packages...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
  echo Package installation failed.
  pause
  exit /b 1
)
echo [4/4] Installing Playwright Microsoft Edge...
".venv\Scripts\python.exe" -m playwright install msedge
if errorlevel 1 (
  echo Edge browser setup failed. Check your internet connection and retry.
  pause
  exit /b 1
)
echo.
echo Setup complete. Run run_dashboard.bat to open the dashboard.
pause
