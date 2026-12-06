@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Project environment not found. Run these commands first:
    echo   py -m venv .venv
    echo   .venv\Scripts\python.exe -m pip install -r requirements.txt
    if /I not "%~1"=="--no-pause" pause
    exit /b 1
)
".venv\Scripts\python.exe" -B main.py analyze --overwrite
set "RUN_RESULT=%ERRORLEVEL%"
if "%RUN_RESULT%"=="0" (
    echo.
    echo Predictions saved to: %CD%\reports\company_predictions.csv
) else (
    echo.
    echo Analysis failed. See the message above.
)
if /I not "%~1"=="--no-pause" pause
exit /b %RUN_RESULT%
