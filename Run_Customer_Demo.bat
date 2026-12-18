@echo off
title Customer Software Activation Demo
cd /d "%~dp0"
echo Starting Customer Software Demo (Billing Software v3.0)...
python customer_app_demo.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Application exited with error code %ERRORLEVEL%.
    pause
)

