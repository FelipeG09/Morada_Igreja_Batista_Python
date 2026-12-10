@echo off
rem Sobe o site neste computador. Na primeira vez, instala o que falta.
cd /d "%~dp0"
if not exist .venv (
    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
)
set DJANGO_DEBUG=1
.venv\Scripts\python manage.py migrate
start "" http://localhost:8000
.venv\Scripts\python manage.py runserver
