@echo off
cd /d "%~dp0"
echo Streamlit arayuzu baslatiliyor...
".venv\Scripts\streamlit.exe" run app\streamlit_app.py
pause
