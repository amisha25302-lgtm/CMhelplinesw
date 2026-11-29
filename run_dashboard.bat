@echo off
title CM Helpline Executive Dashboard
cd /d "%~dp0"
echo Starting CM Helpline Executive Grievance Dashboard...
call .venv\Scripts\activate.bat
streamlit run app.py --server.port 8501 --server.headless false
pause
