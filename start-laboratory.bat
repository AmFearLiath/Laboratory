@echo off
REM Start Laboratory from the repository root on Windows.
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3 -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
if not exist .env copy .env.example .env
echo.
echo Starting Laboratory at http://127.0.0.1:8000
echo Make sure Ollama is running locally.
echo.
uvicorn laboratory.app:app --app-dir backend --host 127.0.0.1 --port 8000
pause
