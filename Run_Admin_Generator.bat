@echo off
title Activation Key Generator - Admin Software
cd /d "%~dp0"
echo Starting Activation Key Generator...
python admin_gui.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Application exited with error code %ERRORLEVEL%.
    pause
)

