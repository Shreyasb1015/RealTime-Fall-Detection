@echo off
REM Quick Stop Wrapper for Fall Detection System
REM Double-click this file to stop the system

cd /d "%~dp0"
powershell -ExecutionPolicy Bypass -File ".\stop.ps1"
pause
