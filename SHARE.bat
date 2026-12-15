@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
call "%~dp0scripts\launch.bat" scripts.share
if errorlevel 1 (
  echo The share package could not be created.
  pause
  exit /b 1
)
pause
