@echo off
title Web Activation Key Generator
cd /d "%~dp0"
echo Starting Web Admin at http://127.0.0.1:5000...
start http://127.0.0.1:5000
python web_admin.py
pause

