@echo off
cd /d "%~dp0"
if exist "%~dp0.venv\Scripts\python.exe" (
    "%~dp0.venv\Scripts\python.exe" -m jumpingjack %*
) else (
    python -m jumpingjack %*
)
if errorlevel 1 pause
