@echo off
REM Atalho para rodar o script PowerShell sem restrições de política
powershell -ExecutionPolicy Bypass -File "%~dp0start.ps1"
pause
