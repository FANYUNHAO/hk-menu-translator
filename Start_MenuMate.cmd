@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel% equ 0 (
    py -3 run.py
    pause
    exit /b
)
where python >nul 2>nul
if %errorlevel% equ 0 (
    python run.py
    pause
    exit /b
)
if exist "C:\Users\14103\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" (
    "C:\Users\14103\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" run.py
    pause
    exit /b
)
echo Python 3.10 or newer is required. Install from python.org, then try again.
pause
