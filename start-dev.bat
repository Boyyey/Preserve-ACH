@echo off
REM Preserve-ACH — start backend + frontend, each in its own console window.
REM First run only: run start-backend.bat once, then:
REM   alembic upgrade head
REM   python -m app.seed
REM   python -m app.import_dataset ..\data\imports\nakle_lexemes.json
REM   python -m app.import_dataset ..\data\imports\larestanica_lexemes.json
start "Preserve-ACH Backend" cmd /k "%~dp0start-backend.bat"
timeout /t 3 /nobreak >nul
start "Preserve-ACH Frontend" cmd /k "%~dp0start-frontend.bat"
echo.
echo Backend:  http://localhost:8000  (API docs: /docs)
echo Frontend: http://localhost:3000
echo.
