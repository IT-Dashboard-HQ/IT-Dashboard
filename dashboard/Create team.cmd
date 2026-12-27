@echo off
setlocal
title IT-Dashboard: create the team
cd /d "%~dp0"
set "PY="
for /f "delims=" %%P in ('dir /b /ad /o:n "..\tools\python-*" 2^>nul') do if exist "..\tools\%%P\python.exe" set "PY=..\tools\%%P\python.exe"
if not defined PY where py >nul 2>nul && set "PY=py"
if not defined PY echo Python not found. It is expected in the folder tools of Hermes. & pause & exit /b 1
chcp 65001 >nul
"%PY%" -I team.py %*
pause
