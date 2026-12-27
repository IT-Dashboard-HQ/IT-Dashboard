@echo off
setlocal
title IT-Dashboard: new login
cd /d "%~dp0"
set "PY="
for /f "delims=" %%P in ('dir /b /ad /o:n "..\tools\python-*" 2^>nul') do if exist "..\tools\%%P\python.exe" set "PY=..\tools\%%P\python.exe"
if not defined PY where py >nul 2>nul && set "PY=py"
if not defined PY echo Python not found. & pause & exit /b 1
"%PY%" -I dashboard.py --zugang
pause
