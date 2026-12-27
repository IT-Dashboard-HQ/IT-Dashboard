@echo off
setlocal
title IT-Dashboard: update
cd /d "%~dp0"
set "PY="
for /f "delims=" %%P in ('dir /b /ad /o:n "..\tools\python-*" 2^>nul') do if exist "..\tools\%%P\python.exe" set "PY=..\tools\%%P\python.exe"
if not defined PY where py >nul 2>nul && set "PY=py"
if not defined PY echo Python not found. It is expected in the folder tools of Hermes. & pause & exit /b 1
chcp 65001 >nul
rem Eine Zeile mit Absicht: Das Update ersetzt auch diese Datei, danach darf hier nichts mehr gelesen werden.
"%PY%" -I update.py %* & pause & exit /b
