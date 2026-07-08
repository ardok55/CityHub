@echo off

REM Se placer dans le dossier du projet
cd /d C:\Users\u008812\Desktop\citydatahub_project

REM Journal des exécutions
echo ====================================== >> weather.log
echo %date% %time% >> weather.log

REM Exécution de la mise à jour météo
python manage.py update_weather >> weather.log 2>&1

echo. >> weather.log