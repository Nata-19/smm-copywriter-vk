@echo off
cd /d "%~dp0"
echo ==========================================
echo    SMM-kopirayter dlya VKontakte
echo ==========================================
echo.
echo Zapusk prilozheniya...
echo Brauzer otkroetsya sam na  http://localhost:8000
echo.
echo Chtoby ostanovit prilozhenie - zakroyte eto okno.
echo.
".venv\Scripts\python.exe" run.py
echo.
echo Prilozhenie ostanovleno.
pause
