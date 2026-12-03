@echo off
setlocal
cd /d "%~dp0"
set "VENV=%~dp0..\ai-pn2-venv"
set "PY=%VENV%\Scripts\python.exe"
if not exist "%PY%" python -m venv "%VENV%"
if not exist "%PY%" goto fail
"%PY%" -c "import django, ezdxf, openpyxl" >nul 2>&1
if errorlevel 1 "%PY%" -m pip install -r requirements.txt
"%PY%" scripts\dev.py %*
if errorlevel 1 goto fail
exit /b 0
:fail
pause
exit /b 1
