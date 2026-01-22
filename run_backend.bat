@echo off
cd /d "%~dp0"
if exist backend\venv\Scripts\activate.bat (
    call backend\venv\Scripts\activate.bat
    python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
) else (
    echo Virtual environment not found. Please run setup first.
    pause
)
