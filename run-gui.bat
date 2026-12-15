@echo off
REM Launch the Fuck Data Brokers GUI on Windows.
cd /d "%~dp0"
where pythonw >nul 2>nul
if %errorlevel%==0 (
    start "" pythonw gui_app.py %*
) else (
    where python >nul 2>nul
    if %errorlevel%==0 (
        python gui_app.py %*
    ) else (
        echo Python not found. Install Python 3 from python.org, then run this again.
        pause
    )
)