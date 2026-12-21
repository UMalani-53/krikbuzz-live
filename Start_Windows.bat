@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3 -m venv .venv || goto failed
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto failed
echo Open http://127.0.0.1:8080 when the server starts. Press Ctrl+C to stop.
".venv\Scripts\python.exe" server.py
pause
exit /b
:failed
echo Check Python 3.12 installation, py launcher and internet connection.
pause
