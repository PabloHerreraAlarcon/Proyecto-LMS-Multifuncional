@echo off
echo Iniciando el servidor de Lanta...
cd /d "%~dp0"
call venv\Scripts\activate
python manage.py runserver
pause
