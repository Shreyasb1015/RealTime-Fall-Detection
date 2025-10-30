@echo off
REM Quick Start Wrapper for Fall Detection System
REM Double-click this file to start the system

cd /d "%~dp0"
powershell -ExecutionPolicy Bypass -File ".\start.ps1"
pause
