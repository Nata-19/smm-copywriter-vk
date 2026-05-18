@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Запуск приложения "СММ-копирайтер для ВКонтакте"...
echo.
echo Браузер откроется автоматически на http://localhost:8000
echo Чтобы остановить приложение — просто закройте это окно.
echo.
".venv\Scripts\python.exe" run.py
echo.
echo Приложение остановлено.
pause
