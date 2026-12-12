@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -B scripts\setup_environment.py
) else (
    py -3 --version >nul 2>&1
    if not errorlevel 1 (
        py -3 -B scripts\setup_environment.py
    ) else (
        python --version >nul 2>&1
        if errorlevel 1 (
            echo Python was not found. Install Python from python.org and enable Add Python to PATH.
            if /I not "%~1"=="--no-pause" pause
            exit /b 1
        )
        python -B scripts\setup_environment.py
    )
)
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" echo Setup failed. See the message above.
if /I not "%~1"=="--no-pause" pause
exit /b %RESULT%
