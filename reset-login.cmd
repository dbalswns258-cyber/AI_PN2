@echo off
cd /d "%~dp0"
"%~dp0..\ai-pn2-venv\Scripts\python.exe" manage.py resetlogin %*
pause
