@echo off
setlocal
cd /d "%~dp0"

set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"

if exist "%PYTHON_EXE%" (
    "%PYTHON_EXE%" "%~dp0run_app.py"
) else (
    where py >nul 2>&1
    if %errorlevel% equ 0 (
        py -3 "%~dp0run_app.py"
    ) else (
    where python >nul 2>&1
    if %errorlevel% neq 0 (
        echo Error: Python 3 is required but was not found.
        echo Install Python 3.11 or newer from https://www.python.org/downloads/
        pause
        exit /b 1
    )
    python "%~dp0run_app.py"
    )
)

endlocal