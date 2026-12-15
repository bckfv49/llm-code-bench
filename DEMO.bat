@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
call "%~dp0scripts\launch.bat" scripts.offline
if errorlevel 1 (
  echo Could not rebuild the report. Open DASHBOARD.html to view the saved results.
  pause
  exit /b 1
)
start "" "%~dp0runs\demo.html"
