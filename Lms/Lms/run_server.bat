@echo off
cd /d "C:\Users\Pavan Kumar\Desktop\Lms\lms_project"
call ..\\.venv\\Scripts\\activate.bat
python manage.py runserver 0.0.0.0:8000
pause
