@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
call "%~dp0scripts\launch.bat" scripts.start
if errorlevel 1 (
  echo Check the error above. No key is required for DEMO.bat.
  pause
  exit /b 1
)
if exist "runs\budget.html" start "" "%~dp0runs\budget.html"
pause
