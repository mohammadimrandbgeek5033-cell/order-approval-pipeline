@echo off
cd /d "%~dp0"
set "PYTHON=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if not exist "%PYTHON%" set "PYTHON=python"
"%PYTHON%" lab.py --escalate 20
if errorlevel 1 exit /b 1
"%PYTHON%" -m unittest -v
if errorlevel 1 exit /b 1
if "%~1"=="--check" exit /b 0
start "" "practice\dashboard.html"
pause
