@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 run_local.py
) else (
    python run_local.py
)
if errorlevel 1 (
    echo.
    echo Yoyolov could not start. Check that Python 3 is installed.
    pause
)
