@echo off
title Janarthanan Portfolio Server
color 0B
echo ==============================================================================
echo  STARTING JANARTHANAN FULL STACK DEVELOPER PORTFOLIO
echo ==============================================================================
echo.

cd /d "%~dp0"

:: Check for python executable
where python >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    set PY_CMD=python
    goto RUN
)

where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    set PY_CMD=py
    goto RUN
)

if exist "D:\Bone-Fracture-AI\venv\Scripts\python.exe" (
    set PY_CMD="D:\Bone-Fracture-AI\venv\Scripts\python.exe"
    goto RUN
)

echo [ERROR] Python was not found in your system PATH!
echo Please install Python 3.10+ from python.org and tick "Add python.exe to PATH".
pause
exit /b 1

:RUN
echo [INFO] Starting Flask Development Server for Desktop and Mobile...
echo [INFO] Local PC URL        : http://127.0.0.1:5000/
echo [INFO] MOBILE PHONE ON WI-FI: http://10.101.226.72:5000/
echo [INFO] Admin Dashboard     : http://127.0.0.1:5000/admin/login
echo.
echo NOTE: On your mobile phone, do NOT type "localhost".
echo Type your computer's Wi-Fi IP: http://10.101.226.72:5000/
echo.
%PY_CMD% app.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [NOTICE] Server terminated. Press any key to exit.
    pause
)
