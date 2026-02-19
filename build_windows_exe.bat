@echo off
setlocal

REM Build a standalone Windows .exe for the Pomodoro app.
REM Usage: double-click this file OR run from Command Prompt.

where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found in PATH. Please install Python 3.9+ and try again.
  exit /b 1
)

python -m pip install --upgrade pip
if errorlevel 1 exit /b 1

python -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

python -m PyInstaller --noconfirm --onefile --windowed --name Pomodoro pomodoro_app.py
if errorlevel 1 exit /b 1

echo.
echo Build complete!
echo Your executable is here: dist\Pomodoro.exe
endlocal
