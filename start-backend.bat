@echo off
REM Preserve-ACH — backend (FastAPI + corpus API)
REM First run only: alembic upgrade head && python -m app.seed
cd /d "%~dp0backend"
call .venv\Scripts\activate.bat
uvicorn app.main:app --reload --port 8000
pause
