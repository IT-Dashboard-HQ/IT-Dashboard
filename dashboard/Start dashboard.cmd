@echo off
setlocal
cd /d "%~dp0"
set "PY="
for /f "delims=" %%P in ('dir /b /ad /o:n "..\tools\python-*" 2^>nul') do if exist "..\tools\%%P\python.exe" set "PY=..\tools\%%P"
if not defined PY goto eigenes
rem Ohne Fenster: pythonw startet das Dashboard im Hintergrund und beendet sich wieder.
if exist "%PY%\pythonw.exe" (
  start "" "%PY%\pythonw.exe" -I dashboard.py --unsichtbar --browser
  exit /b 0
)
start "IT-Dashboard" /min "%PY%\python.exe" -I dashboard.py --browser
exit /b 0
:eigenes
where py >nul 2>nul && start "IT-Dashboard" /min py -I dashboard.py --browser && exit /b 0
echo Python not found. It is expected in the folder tools of Hermes.
pause
exit /b 1
