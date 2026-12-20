@echo off
cd /d "%~dp0"
python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if /I "%1"=="--builder" pip install -r requirements-builder.txt
python -m imperial.main
pause
