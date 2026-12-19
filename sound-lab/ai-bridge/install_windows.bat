@echo off
setlocal
cd /d "%~dp0"
py -3.11 -m venv .venv
if errorlevel 1 (
  echo Python 3.11 was not found. Install Python 3.11 and enable the py launcher.
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Installation failed. Check the LiveSynth hardware and PyTorch requirements in README.md.
  pause
  exit /b 1
)
echo.
echo Installation complete. Run start_windows.bat to start the local AI bridge.
pause
